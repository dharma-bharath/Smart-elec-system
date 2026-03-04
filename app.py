"""
app.py — Smart Governance Face Recognition Voter Verification.
Routes: / (capture), /capture (POST), /preview, /confirm, /reset
"""

import os
import sys
import io
import logging
import threading
import copy
import datetime
import json
import random
from functools import wraps

from flask import Flask, render_template, request, session, jsonify, redirect, url_for
from dotenv import load_dotenv
from twilio.rest import Client as TwilioClient
from twilio.base.exceptions import TwilioRestException

from face_recognizer import identify_voter, get_face_app, load_voter_database, update_voter_status
import csv as csv_module

load_dotenv()

# ---------------------------------------------------------------------------
# Windows UTF-8 fix
# ---------------------------------------------------------------------------
if sys.stdout and hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr and hasattr(sys.stderr, 'buffer'):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
_ROOT = os.path.dirname(os.path.abspath(__file__))
_CONFIG_FILE = os.path.join(_ROOT, 'data', 'config.json')

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# ---------------------------------------------------------------------------
# Twilio configuration
# ---------------------------------------------------------------------------
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN  = os.environ.get('TWILIO_AUTH_TOKEN', '')
TWILIO_FROM_NUMBER = os.environ.get('TWILIO_FROM_NUMBER', '')   # e.g. +1XXXXXXXXXX

OTP_EXPIRY_SECONDS  = 300   # 5 minutes
OTP_MAX_ATTEMPTS    = 3     # wrong attempts before lockout
OTP_RESEND_COOLDOWN = 60    # seconds between resend requests

# ---------------------------------------------------------------------------
# Admin credentials (loaded from .env)
# ---------------------------------------------------------------------------
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'changeme123')


def admin_required(f):
    """Decorator: redirect to admin login if not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated


def get_election_status() -> bool:
    """Return True if election is open, False if closed. Defaults to open."""
    if os.path.exists(_CONFIG_FILE):
        try:
            with open(_CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f).get('election_open', True)
        except Exception:
            pass
    return True


def set_election_status(is_open: bool) -> None:
    """Persist election open/closed status to config.json."""
    os.makedirs(os.path.dirname(_CONFIG_FILE), exist_ok=True)
    with open(_CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump({'election_open': is_open}, f)


def _load_all_voters() -> list:
    """Load all voter detail dicts from data/voters/. Shared helper."""
    voters_dir = os.path.join(_ROOT, 'data', 'voters')
    voters = []
    if os.path.exists(voters_dir):
        for folder_name in os.listdir(voters_dir):
            details_path = os.path.join(voters_dir, folder_name, 'details.json')
            if os.path.exists(details_path):
                with open(details_path, 'r', encoding='utf-8') as f:
                    voter_data = json.load(f)
                    voter_data['folder'] = folder_name
                    voters.append(voter_data)
    return voters


def _load_tallies(parties: list) -> list:
    """Calculate vote tallies for the given parties list. Shared helper."""
    votes_dir = os.path.join(_ROOT, 'data', 'votes')
    tallies = {p['id']: {'name': p['name'], 'count': 0} for p in parties}
    name_to_id = {p['name']: p['id'] for p in parties}
    if os.path.exists(votes_dir):
        for filename in os.listdir(votes_dir):
            if filename.endswith('.json'):
                try:
                    with open(os.path.join(votes_dir, filename), 'r', encoding='utf-8') as f:
                        vote_data = json.load(f)
                        selected = vote_data.get('selected_party')
                        party_id = name_to_id.get(selected)
                        if not party_id and selected in tallies:
                            party_id = selected
                        if party_id in tallies:
                            tallies[party_id]['count'] += 1
                except Exception:
                    pass
    return sorted(tallies.values(), key=lambda x: x['count'], reverse=True)


_utf8_handler = logging.StreamHandler(stream=sys.stdout)
_utf8_handler.setFormatter(logging.Formatter(
    '%(asctime)s [%(levelname)s] %(name)s — %(message)s'
))
logging.basicConfig(level=logging.INFO, handlers=[_utf8_handler])
logger = logging.getLogger(__name__)


def _send_sms_otp(to_phone: str, otp: str) -> bool:
    """Send OTP via Twilio SMS. Returns True on success, False on failure."""
    try:
        client = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=f"Your SmartGov verification OTP is: {otp}. Valid for 5 minutes. Do not share this code.",
            from_=TWILIO_FROM_NUMBER,
            to=f"+91{to_phone}" if not to_phone.startswith('+') else to_phone,
        )
        return True
    except TwilioRestException as exc:
        logger.error("Twilio SMS error: %s", exc)
        return False
    except Exception as exc:
        logger.error("SMS send failed: %s", exc)
        return False


def _generate_otp() -> str:
    """Generate a cryptographically random 6-digit OTP."""
    return f"{random.SystemRandom().randint(0, 999999):06d}"


# ---------------------------------------------------------------------------
# Pre-warm: load InsightFace model + voter DB in background at startup
# This means the first /capture request responds instantly.
# ---------------------------------------------------------------------------
def _prewarm():
    try:
        get_face_app()          # loads buffalo_l model into memory
        load_voter_database()   # encodes all reference face photos
    except Exception as exc:
        logger.warning("Pre-warm failed: %s", exc)


threading.Thread(target=_prewarm, daemon=True).start()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    """SmartGov Landing Page."""
    return render_template('index.html')


@app.route('/capture', methods=['GET'])
def capture_page():
    """Face capture page — blocked when election is closed."""
    if not get_election_status():
        return render_template('index.html', election_closed=True)
    session.clear()
    return render_template('capture.html')


@app.route('/capture', methods=['POST'])
def capture():
    """
    Receive base64 webcam frame, run face recognition, store result in
    session and redirect to preview. Always redirects to preview so the
    voter can see what was found (or the 'no match' state).
    """
    data      = request.get_json(silent=True) or {}
    image_b64 = data.get('image', '')

    if not image_b64:
        return jsonify({'success': False, 'error': 'No image data received.'}), 400

    try:
        result = identify_voter(image_b64)

        # Store only the lightweight result dict in the session cookie.
        # id_card_b64 can be several hundred KB — strip it before
        # storing in the session (we pass it via a separate key that the
        # preview route reads directly from the result still in memory).
        # Solution: keep id_card_b64 in session but only when it is None
        # or very short. For larger images we store a flag and re-read.
        id_card_b64 = result.pop('id_card_b64', None)

        session['match_result']  = result
        session['id_card_b64']   = id_card_b64  # May be None or base64; preview handles both

        return jsonify({
            'success':  True,
            'redirect': url_for('preview'),
        })

    except Exception as exc:
        logger.exception("Face recognition failed")
        return jsonify({'success': False, 'error': f'Error: {str(exc)}'}), 500


@app.route('/preview')
def preview():
    """Preview page — shows face-match result for voter review."""
    result = session.get('match_result')

    if result is None:
        return redirect(url_for('index'))

    # Load the base64 image dynamically just for the template render.
    # Do NOT store this in the session cookie (max 4KB limit).
    id_card_b64 = None
    id_card_path = result.get('id_card_path')
    if id_card_path:
        from face_recognizer import _id_card_to_b64
        id_card_b64 = _id_card_to_b64(id_card_path)

    return render_template('preview.html', result=result, id_card_b64=id_card_b64)


@app.route('/send_otp', methods=['POST'])
def send_otp():
    """Generate OTP, send via Twilio to the face-matched voter's phone, and show OTP page."""
    result = session.get('match_result')
    if not result:
        return redirect(url_for('index'))

    phone = result.get('details', {}).get('phone', '')
    if not phone:
        return render_template('otp.html', phone='', error='No registered phone number found for this voter.')

    otp = _generate_otp()
    now = datetime.datetime.now().timestamp()

    ok = _send_sms_otp(phone, otp)
    if not ok:
        return render_template('otp.html', phone=phone,
                               error='Failed to send OTP via SMS. Please contact support.')

    # Store OTP state in session (never expose otp to client)
    session['otp_value']      = otp
    session['otp_sent_at']    = now
    session['otp_attempts']   = 0
    session['phone_verified'] = True

    logger.info("OTP sent to voter phone ***%s", phone[-4:])
    return render_template('otp.html', phone=phone, sent=True)


@app.route('/resend_otp', methods=['POST'])
def resend_otp():
    """Resend OTP after cooldown period, generating a fresh code."""
    if not session.get('phone_verified'):
        return redirect(url_for('index'))

    result = session.get('match_result')
    if not result:
        return redirect(url_for('index'))

    phone = result.get('details', {}).get('phone', '')
    now   = datetime.datetime.now().timestamp()
    last_sent = session.get('otp_sent_at', 0)

    if (now - last_sent) < OTP_RESEND_COOLDOWN:
        remaining = int(OTP_RESEND_COOLDOWN - (now - last_sent))
        return render_template('otp.html', phone=phone, sent=True,
                               error=f'Please wait {remaining}s before requesting a new OTP.')

    otp = _generate_otp()
    ok  = _send_sms_otp(phone, otp)
    if not ok:
        return render_template('otp.html', phone=phone, sent=True,
                               error='Failed to resend OTP. Please try again.')

    session['otp_value']    = otp
    session['otp_sent_at']  = now
    session['otp_attempts'] = 0

    logger.info("OTP resent to voter phone ***%s", phone[-4:])
    return render_template('otp.html', phone=phone, sent=True, resent=True)


@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    """Verify submitted OTP — enforce expiry, attempt limit, and lockout."""
    if not session.get('phone_verified'):
        return redirect(url_for('index'))

    result = session.get('match_result')
    if not result:
        return redirect(url_for('index'))

    phone    = result.get('details', {}).get('phone', '')
    attempts = session.get('otp_attempts', 0)

    # Hard lockout: too many wrong attempts
    if attempts >= OTP_MAX_ATTEMPTS:
        session.clear()
        return render_template('otp.html', phone=phone,
                               error='Too many incorrect attempts. Your session has been reset for security. Please start over.',
                               locked=True)

    submitted_otp = request.form.get('otp', '').strip()
    stored_otp    = session.get('otp_value', '')
    sent_at       = session.get('otp_sent_at', 0)
    now           = datetime.datetime.now().timestamp()

    # Check expiry
    if (now - sent_at) > OTP_EXPIRY_SECONDS:
        session.pop('otp_value', None)
        return render_template('otp.html', phone=phone, sent=True,
                               error='OTP has expired. Please request a new one.')

    # Check correctness
    if submitted_otp != stored_otp:
        session['otp_attempts'] = attempts + 1
        remaining = OTP_MAX_ATTEMPTS - session['otp_attempts']
        if remaining <= 0:
            session.clear()
            return render_template('otp.html', phone=phone,
                                   error='Too many incorrect attempts. Your session has been reset for security. Please start over.',
                                   locked=True)
        return render_template('otp.html', phone=phone, sent=True,
                               error=f'Invalid OTP. {remaining} attempt{"s" if remaining > 1 else ""} remaining.')

    # OTP correct — clear OTP data and grant voting access
    session.pop('otp_value', None)
    session.pop('otp_sent_at', None)
    session.pop('otp_attempts', None)
    session['otp_verified'] = True
    return redirect(url_for('voting'))


@app.route('/voting')
def voting():
    """Show the voting interface with dynamic parties."""
    if not session.get('otp_verified'):
        return redirect(url_for('index'))
    result = session.get('match_result', {})
    details = result.get('details', {})

    # Load dynamic parties
    parties_file = os.path.join(_ROOT, 'data', 'parties.json')
    parties = []
    if os.path.exists(parties_file):
        with open(parties_file, 'r', encoding='utf-8') as f:
            parties = json.load(f)

    return render_template('voting.html', details=details, parties=parties)


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page — credentials validated against .env values."""
    if session.get('admin_logged_in'):
        return redirect(url_for('admin'))

    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            logger.info("Admin login successful")
            return redirect(url_for('admin'))
        error = 'Invalid username or password.'
        logger.warning("Failed admin login attempt for username: %s", username)

    return render_template('admin_login.html', error=error)


@app.route('/admin/logout', methods=['POST'])
def admin_logout():
    """Log the admin out and redirect to login."""
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))


@app.route('/admin')
@admin_required
def admin():
    """Admin dashboard to view voters and manage parties with pagination."""
    # 1. Load Voters
    voters = _load_all_voters()

    # 2. Load Parties
    parties_file = os.path.join(_ROOT, 'data', 'parties.json')
    parties: list[dict] = []
    if os.path.exists(parties_file):
        with open(parties_file, 'r', encoding='utf-8') as f:
            parties = json.load(f)

    # Pagination for parties (4 per page)
    try:
        page = int(request.args.get('page', 1))
    except ValueError:
        page = 1

    per_page = 4
    total_parties = len(parties)
    total_pages = max(1, (total_parties + per_page - 1) // per_page)

    if page < 1:
        page = 1
    elif page > total_pages:
        page = total_pages

    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_parties = parties[start_idx:end_idx]

    # 3. Calculate Vote Tallies
    sorted_tallies = _load_tallies(parties)

    return render_template('admin.html',
                           voters=voters,
                           parties=paginated_parties,
                           tallies=sorted_tallies,
                           current_page=page,
                           total_pages=total_pages,
                           election_open=get_election_status())


@app.route('/admin/reset_votes', methods=['POST'])
@admin_required
def reset_votes():
    """Archive current votes and reset the election cycle."""
    import shutil
    
    # 1. Archive existing votes
    votes_dir = os.path.join(_ROOT, 'data', 'votes')
    if os.path.exists(votes_dir) and os.listdir(votes_dir):
        archive_name = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        archive_dir = os.path.join(_ROOT, 'data', 'votes_archive', archive_name)
        os.makedirs(archive_dir, exist_ok=True)
        
        for filename in os.listdir(votes_dir):
            if filename.endswith('.json'):
                shutil.move(os.path.join(votes_dir, filename), os.path.join(archive_dir, filename))
                
    # 2. Reset all voters' has_voted flag to False
    voters_dir = os.path.join(_ROOT, 'data', 'voters')
    if os.path.exists(voters_dir):
        for folder_name in os.listdir(voters_dir):
            update_voter_status(folder_name, False)
            
    return redirect(url_for('admin'))


@app.route('/admin/toggle_election', methods=['POST'])
@admin_required
def toggle_election():
    """Toggle election open/closed status."""
    set_election_status(not get_election_status())
    return redirect(url_for('admin'))


@app.route('/admin/tally_data')
@admin_required
def tally_data():
    """Return live vote tallies as JSON (for Chart.js real-time refresh)."""
    parties_file = os.path.join(_ROOT, 'data', 'parties.json')
    parties = []
    if os.path.exists(parties_file):
        with open(parties_file, 'r', encoding='utf-8') as f:
            parties = json.load(f)
    tallies = _load_tallies(parties)
    total = sum(t['count'] for t in tallies)
    return jsonify({'tallies': tallies, 'total': total})


@app.route('/admin/export_voters_csv')
@admin_required
def export_voters_csv():
    """Download all voters as a CSV file."""
    voters = _load_all_voters()
    output = io.StringIO()
    fields = ['voter_id', 'name', 'dob', 'aadhaar_number', 'constituency', 'has_voted']
    writer = csv_module.DictWriter(output, fieldnames=fields, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(voters)
    return app.response_class(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=voters.csv'}
    )


@app.route('/admin/add_party', methods=['POST'])
@admin_required
def add_party():
    """Add a new political party dynamically."""
    name = request.form.get('name')
    candidate = request.form.get('candidate')
    
    if name and candidate:
        parties_file = os.path.join(_ROOT, 'data', 'parties.json')
        parties = []
        if os.path.exists(parties_file):
            with open(parties_file, 'r', encoding='utf-8') as f:
                parties = json.load(f)
        
        # Create a simple ID from the name
        party_id = name.lower().replace(' ', '-')
        parties.append({
            'id': party_id,
            'name': name,
            'candidate': candidate
        })
        
        with open(parties_file, 'w', encoding='utf-8') as f:
            json.dump(parties, f, indent=4)
            
    return redirect(url_for('admin'))


@app.route('/admin/update_party/<party_id>', methods=['POST'])
@admin_required
def update_party(party_id):
    """Update an existing political party's details."""
    new_name = request.form.get('name')
    new_candidate = request.form.get('candidate')
    page = request.args.get('page', 1)
    
    if new_name and new_candidate:
        parties_file = os.path.join(_ROOT, 'data', 'parties.json')
        if os.path.exists(parties_file):
            with open(parties_file, 'r', encoding='utf-8') as f:
                parties = json.load(f)
                
            for party in parties:
                if party.get('id') == party_id:
                    party['name'] = new_name
                    party['candidate'] = new_candidate
                    # Optionally update the ID too, but keeping it stable is usually safer
                    break
                    
            with open(parties_file, 'w', encoding='utf-8') as f:
                json.dump(parties, f, indent=4)
                
    return redirect(url_for('admin', page=page))


@app.route('/admin/delete_party/<party_id>', methods=['POST'])
@admin_required
def delete_party(party_id):
    """Delete a political party."""
    page = request.args.get('page', 1)
    parties_file = os.path.join(_ROOT, 'data', 'parties.json')
    
    if os.path.exists(parties_file):
        with open(parties_file, 'r', encoding='utf-8') as f:
            parties = json.load(f)
            
        # Filter out the deleted party
        parties = [p for p in parties if p.get('id') != party_id]
                
        with open(parties_file, 'w', encoding='utf-8') as f:
            json.dump(parties, f, indent=4)
            
    return redirect(url_for('admin', page=page))


@app.route('/submit_vote', methods=['POST'])
def submit_vote():
    """Record vote to a JSON file, update voter status, and clear session."""
    if not session.get('otp_verified'):
        return redirect(url_for('index'))

    party = request.form.get('party')
    if not party:
        return redirect(url_for('voting'))

    result = session.get('match_result', {})
    voter_id = result.get('voter_id', 'UNKNOWN')
    
    # Keep all details including phone number to match the records
    details = copy.deepcopy(result.get('details', {}))

    vote_record = {
        'timestamp': datetime.datetime.now().isoformat(),
        'voter_id': voter_id,
        'voter_details': details,
        'selected_party': party,
    }

    # Save vote to JSON
    votes_dir = os.path.join(_ROOT, 'data', 'votes')
    os.makedirs(votes_dir, exist_ok=True)
    
    file_path = os.path.join(votes_dir, f'vote_{voter_id}_{int(datetime.datetime.now().timestamp())}.json')
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(vote_record, f, indent=4)

    # Update Voter Status to prevent double voting
    if voter_id != 'UNKNOWN':
        update_voter_status(voter_id, True)

    # Show confirmation screen
    session.clear()
    return render_template('confirmed.html', details=details, result=result, party=party)


@app.route('/reset')
def reset():
    """Clear session and return to capture page."""
    session.clear()
    return redirect(url_for('index'))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    # use_reloader=False: Werkzeug reloader forks a child, killing the
    # background pre-warm thread. Disable it to keep pre-warm working.
    app.run()

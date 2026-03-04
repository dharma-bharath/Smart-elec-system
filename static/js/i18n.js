/**
 * i18n.js — SmartGov front-end translations
 * Languages: English (en), Tamil (ta), Hindi (hi), Telugu (te)
 * Usage: Add data-i18n="key" on any element to have its textContent replaced.
 */
(function () {
  'use strict';

  var translations = {
    en: {
      'nav.admin':           'Admin',
      'nav.subtitle':        'Election Identity Portal',
      'footer.text':         '© 2026 Smart Governance Initiative · All data processed locally.',
      // Index
      'hero.title':          'Welcome to SmartGov',
      'hero.sub':            'Secure, AI-powered election identity verification & voting portal.',
      'portal.voter.title':  'Voter Portal',
      'portal.voter.desc':   'Verify your identity with AI face recognition and cast your secure ballot.',
      'portal.admin.title':  'Admin Dashboard',
      'portal.admin.desc':   'Manage political parties, view registered voters, and monitor the election.',
      // Capture
      'capture.heading':     'Verify Your Identity',
      'capture.subtext':     'Look directly at the camera. Keep your face centred in the oval guide.',
      'capture.hint':        'The system will capture automatically once the liveness challenge is completed.',
      'capture.btn':         'Verify Manually',
      'hiw.title':           'How It Works',
      'hiw.1.title':         'Allow Camera Access',
      'hiw.1.desc':          'Click "Allow" when your browser asks for camera permission.',
      'hiw.2.title':         'Face the Camera',
      'hiw.2.desc':          'Centre your face in the oval. Ensure good lighting.',
      'hiw.3.title':         'Complete the Liveness Challenge',
      'hiw.3.desc':          'Follow the on-screen instruction — blink, smile, turn or nod. Proves you are a real person.',
      'hiw.4.title':         'Auto-Capture',
      'hiw.4.desc':          'Once you pass the challenge, your identity is verified automatically.',
      'hiw.5.title':         'Review & Confirm',
      'hiw.5.desc':          'Check matched voter details and confirm to proceed to your ballot.',
      'privacy.note':        'Liveness detection runs entirely in your browser. No video or biometric data is sent to any external server.',
      // Preview
      'preview.matched':     'Matched ID Card',
      'preview.details':     'Voter Details',
      'preview.confirm.sub': 'Confirm these are your details before proceeding.',
      'preview.sendotp':     'Send OTP',
      'preview.tryagain':    'Try Again',
      'field.name':          'Full Name',
      'field.dob':           'Date of Birth',
      'field.aadhaar':       'Aadhaar Number',
      'field.voterid':       'Voter ID',
      'field.constituency':  'Constituency',
      'field.phone':         'Phone Number',
      // Voting
      'vote.heading':        'Cast Your Vote',
      'vote.select':         'Select your preferred candidate/party below.',
      'vote.submit':         'Submit Vote',
      // OTP
      'otp.heading':         'OTP Verification',
      'otp.label':           'Enter your 6-digit OTP',
      'otp.verify':          'Verify OTP',
      'otp.resend':          'Resend OTP',
      // Confirmed
      'confirmed.heading':   'Vote Cast Successfully!',
      'confirmed.another':   'Verify Another Voter',
    },
    ta: {
      'nav.admin':           'நிர்வாகி',
      'nav.subtitle':        'தேர்தல் அடையாள நுழைவாயில்',
      'footer.text':         '© 2026 ஸ்மார்ட் ஆட்சி முன்முயற்சி · அனைத்து தரவும் உள்ளூரில் செயலாக்கப்படுகிறது.',
      // Index
      'hero.title':          'SmartGov-க்கு வரவேற்கிறோம்',
      'hero.sub':            'பாதுகாப்பான, AI-இயக்கும் தேர்தல் அடையாள சரிபார்ப்பு & வாக்களிப்பு நுழைவாயில்.',
      'portal.voter.title':  'வாக்காளர் நுழைவாயில்',
      'portal.voter.desc':   'AI முக அங்கீகாரம் மூலம் உங்கள் அடையாளத்தை சரிபார்த்து பாதுகாப்பான வாக்கை அளிக்கவும்.',
      'portal.admin.title':  'நிர்வாக டாஷ்போர்டு',
      'portal.admin.desc':   'அரசியல் கட்சிகளை நிர்வகிக்கவும், வாக்காளர்களை பார்க்கவும், தேர்தலை கண்காணிக்கவும்.',
      // Capture
      'capture.heading':     'உங்கள் அடையாளத்தை சரிபார்க்கவும்',
      'capture.subtext':     'கேமராவை நேரடியாக பாருங்கள். உங்கள் முகத்தை நடுவில் வைக்கவும்.',
      'capture.hint':        'உயிர்ப்புத் தன்மை சவால் நிறைவடைந்தவுடன் தானாக படம் எடுக்கப்படும்.',
      'capture.btn':         'கைமுறையாக சரிபார்க்கவும்',
      'hiw.title':           'எப்படி வேலை செய்கிறது',
      'hiw.1.title':         'கேமரா அணுகலை அனுமதிக்கவும்',
      'hiw.1.desc':          'உங்கள் உலாவி கேமரா அனுமதி கேட்கும்போது "அனுமதி" என்பதை கிளிக் செய்யவும்.',
      'hiw.2.title':         'கேமராவை நோக்கவும்',
      'hiw.2.desc':          'உங்கள் முகத்தை நடுவில் வைக்கவும். நல்ல வெளிச்சம் இருக்கட்டும்.',
      'hiw.3.title':         'உயிர்ப்புத் தன்மை சவாலை முடிக்கவும்',
      'hiw.3.desc':          'கண் சிமிட்டவும், சிரிக்கவும், திரும்பவும் அல்லது தலையசைக்கவும். நீங்கள் உண்மையான நபர் என்பதை நிரூபிக்கும்.',
      'hiw.4.title':         'தானியங்கி படம் எடுக்கப்படும்',
      'hiw.4.desc':          'சவால் நிறைவடைந்தவுடன், உங்கள் அடையாளம் தானாக சரிபார்க்கப்படும்.',
      'hiw.5.title':         'மதிப்பாய்வு & உறுதிப்படுத்தவும்',
      'hiw.5.desc':          'பொருந்திய வாக்காளர் விவரங்களை சரிபார்த்து, வாக்கு சீட்டுக்கு தொடரவும்.',
      'privacy.note':        'உயிர்ப்புத் தன்மை கண்டறிதல் உங்கள் உலாவியில் மட்டுமே இயங்கும். வீடியோ அல்லது உயிரியல் தரவு எந்த வெளி சேவையகத்திற்கும் அனுப்பப்படாது.',
      // Preview
      'preview.matched':     'பொருந்திய அடையாள அட்டை',
      'preview.details':     'வாக்காளர் விவரங்கள்',
      'preview.confirm.sub': 'தொடர்வதற்கு முன் இவை உங்கள் விவரங்கள் என்பதை உறுதிப்படுத்தவும்.',
      'preview.sendotp':     'OTP அனுப்பவும்',
      'preview.tryagain':    'மீண்டும் முயற்சிக்கவும்',
      'field.name':          'முழு பெயர்',
      'field.dob':           'பிறந்த தேதி',
      'field.aadhaar':       'ஆதார் எண்',
      'field.voterid':       'வாக்காளர் அடையாள எண்',
      'field.constituency':  'தொகுதி',
      'field.phone':         'தொலைபேசி எண்',
      // Voting
      'vote.heading':        'உங்கள் வாக்கை அளிக்கவும்',
      'vote.select':         'கீழே உங்கள் விருப்பமான வேட்பாளரை / கட்சியை தேர்ந்தெடுக்கவும்.',
      'vote.submit':         'வாக்கை சமர்ப்பிக்கவும்',
      // OTP
      'otp.heading':         'OTP சரிபார்ப்பு',
      'otp.label':           'உங்கள் 6 இலக்க OTP ஐ உள்ளிடவும்',
      'otp.verify':          'OTP சரிபார்க்கவும்',
      'otp.resend':          'OTP மீண்டும் அனுப்பவும்',
      // Confirmed
      'confirmed.heading':   'வாக்கு வெற்றிகரமாக பதிவாயிற்று!',
      'confirmed.another':   'மற்றொரு வாக்காளரை சரிபார்க்கவும்',
    },
    hi: {
      'nav.admin':           'प्रशासक',
      'nav.subtitle':        'चुनाव पहचान पोर्टल',
      'footer.text':         '© 2026 स्मार्ट गवर्नेंस पहल · सभी डेटा स्थानीय रूप से संसाधित।',
      // Index
      'hero.title':          'SmartGov में आपका स्वागत है',
      'hero.sub':            'सुरक्षित, AI-संचालित चुनाव पहचान सत्यापन और मतदान पोर्टल।',
      'portal.voter.title':  'मतदाता पोर्टल',
      'portal.voter.desc':   'AI फेस रिकग्निशन से अपनी पहचान सत्यापित करें और सुरक्षित मत डालें।',
      'portal.admin.title':  'व्यवस्थापक डैशबोर्ड',
      'portal.admin.desc':   'राजनीतिक दलों का प्रबंधन करें, मतदाताओं को देखें और चुनाव की निगरानी करें।',
      // Capture
      'capture.heading':     'अपनी पहचान सत्यापित करें',
      'capture.subtext':     'कैमरे की ओर सीधे देखें। अपना चेहरा अंडाकार मार्गदर्शिका में केंद्रित रखें।',
      'capture.hint':        'लाइवनेस चुनौती पूरी होने पर सिस्टम स्वयं कैप्चर करेगा।',
      'capture.btn':         'मैन्युअल सत्यापन',
      'hiw.title':           'यह कैसे काम करता है',
      'hiw.1.title':         'कैमरा अनुमति दें',
      'hiw.1.desc':          'जब ब्राउज़र कैमरा अनुमति मांगे तो "अनुमति दें" पर क्लिक करें।',
      'hiw.2.title':         'कैमरे की ओर देखें',
      'hiw.2.desc':          'अपना चेहरा अंडाकार में केंद्रित करें। अच्छी रोशनी सुनिश्चित करें।',
      'hiw.3.title':         'लाइवनेस चुनौती पूरी करें',
      'hiw.3.desc':          'स्क्रीन पर दिए निर्देश का पालन करें — पलक झपकाएं, मुस्कुराएं, घुमाएं या सिर हिलाएं।',
      'hiw.4.title':         'स्वचालित कैप्चर',
      'hiw.4.desc':          'चुनौती पास होते ही आपकी पहचान स्वतः सत्यापित हो जाएगी।',
      'hiw.5.title':         'समीक्षा और पुष्टि',
      'hiw.5.desc':          'मिलान किए गए मतदाता विवरण जांचें और मतपत्र के लिए आगे बढ़ें।',
      'privacy.note':        'लाइवनेस डिटेक्शन पूरी तरह आपके ब्राउज़र में होती है। कोई वीडियो या बायोमेट्रिक डेटा बाहर नहीं भेजा जाता।',
      // Preview
      'preview.matched':     'मिलान किया गया ID कार्ड',
      'preview.details':     'मतदाता विवरण',
      'preview.confirm.sub': 'आगे बढ़ने से पहले सुनिश्चित करें कि ये आपके विवरण हैं।',
      'preview.sendotp':     'OTP भेजें',
      'preview.tryagain':    'पुनः प्रयास करें',
      'field.name':          'पूरा नाम',
      'field.dob':           'जन्म तिथि',
      'field.aadhaar':       'आधार संख्या',
      'field.voterid':       'मतदाता पहचान पत्र',
      'field.constituency':  'निर्वाचन क्षेत्र',
      'field.phone':         'फ़ोन नंबर',
      // Voting
      'vote.heading':        'अपना मत डालें',
      'vote.select':         'नीचे अपना पसंदीदा उम्मीदवार / दल चुनें।',
      'vote.submit':         'मत सबमिट करें',
      // OTP
      'otp.heading':         'OTP सत्यापन',
      'otp.label':           'अपना 6 अंकों का OTP दर्ज करें',
      'otp.verify':          'OTP सत्यापित करें',
      'otp.resend':          'OTP पुनः भेजें',
      // Confirmed
      'confirmed.heading':   'मत सफलतापूर्वक दर्ज हो गया!',
      'confirmed.another':   'दूसरे मतदाता की जाँच करें',
    },
    te: {
      'nav.admin':           'నిర్వాహకుడు',
      'nav.subtitle':        'ఎన్నికల గుర్తింపు పోర్టల్',
      'footer.text':         '© 2026 స్మార్ట్ గవర్నెన్స్ ఇనిషియేటివ్ · అన్ని డేటా స్థానికంగా ప్రాసెస్ చేయబడింది.',
      // Index
      'hero.title':          'SmartGov కి స్వాగతం',
      'hero.sub':            'సురక్షిత, AI-ఆధారిత ఎన్నికల గుర్తింపు ధృవీకరణ మరియు ఓటింగ్ పోర్టల్.',
      'portal.voter.title':  'ఓటరు పోర్టల్',
      'portal.voter.desc':   'AI ముఖ గుర్తింపు ద్వారా మీ గుర్తింపు ధృవీకరించి సురక్షిత ఓటు వేయండి.',
      'portal.admin.title':  'నిర్వాహక డాష్‌బోర్డ్',
      'portal.admin.desc':   'రాజకీయ పార్టీలను నిర్వహించండి, ఓటర్లను చూడండి మరియు ఎన్నికలను పర్యవేక్షించండి.',
      // Capture
      'capture.heading':     'మీ గుర్తింపు ధృవీకరించండి',
      'capture.subtext':     'కెమేరాను నేరుగా చూడండి. మీ ముఖాన్ని అండాకార మార్గదర్శిలో మధ్యలో ఉంచండి.',
      'capture.hint':        'జీవన సవాలు పూర్తయిన తర్వాత సిస్టమ్ స్వయంచాలకంగా క్యాప్చర్ చేస్తుంది.',
      'capture.btn':         'మాన్యువల్‌గా ధృవీకరించండి',
      'hiw.title':           'ఇది ఎలా పని చేస్తుంది',
      'hiw.1.title':         'కెమేరా అనుమతి ఇవ్వండి',
      'hiw.1.desc':          'బ్రౌజర్ కెమేరా అనుమతి అడిగినప్పుడు "అనుమతించు" క్లిక్ చేయండి.',
      'hiw.2.title':         'కెమేరా వైపు చూడండి',
      'hiw.2.desc':          'మీ ముఖాన్ని అండాకారంలో మధ్యలో ఉంచండి. మంచి వెలుతురు ఉండాలి.',
      'hiw.3.title':         'జీవన సవాలు పూర్తి చేయండి',
      'hiw.3.desc':          'స్క్రీన్‌పై సూచనను అనుసరించండి — రెప్ప వేయండి, నవ్వండి, తిప్పండి లేదా తలను ఊపండి.',
      'hiw.4.title':         'స్వయంచాలక క్యాప్చర్',
      'hiw.4.desc':          'సవాలు పాస్ అయిన తర్వాత, మీ గుర్తింపు స్వయంచాలకంగా ధృవీకరించబడుతుంది.',
      'hiw.5.title':         'సమీక్షించి నిర్ధారించండి',
      'hiw.5.desc':          'సరిపోలిన ఓటరు వివరాలను తనిఖీ చేసి బ్యాలెట్‌కు కొనసాగండి.',
      'privacy.note':        'జీవన గుర్తింపు మీ బ్రౌజర్‌లోనే జరుగుతుంది. వీడియో లేదా బయోమెట్రిక్ డేటా బాహ్య సర్వర్‌కు పంపబడదు.',
      // Preview
      'preview.matched':     'సరిపోలిన ID కార్డు',
      'preview.details':     'ఓటరు వివరాలు',
      'preview.confirm.sub': 'కొనసాగే ముందు ఇవి మీ వివరాలని నిర్ధారించండి.',
      'preview.sendotp':     'OTP పంపండి',
      'preview.tryagain':    'మళ్ళీ ప్రయత్నించండి',
      'field.name':          'పూర్తి పేరు',
      'field.dob':           'పుట్టిన తేదీ',
      'field.aadhaar':       'ఆధార్ నంబర్',
      'field.voterid':       'ఓటరు ID',
      'field.constituency':  'నియోజకవర్గం',
      'field.phone':         'ఫోన్ నంబర్',
      // Voting
      'vote.heading':        'మీ ఓటు వేయండి',
      'vote.select':         'క్రింద మీకు ఇష్టమైన అభ్యర్థి / పార్టీని ఎంచుకోండి.',
      'vote.submit':         'ఓటు సమర్పించండి',
      // OTP
      'otp.heading':         'OTP ధృవీకరణ',
      'otp.label':           'మీ 6 అంకెల OTP నమోదు చేయండి',
      'otp.verify':          'OTP ధృవీకరించండి',
      'otp.resend':          'OTP మళ్ళీ పంపండి',
      // Confirmed
      'confirmed.heading':   'ఓటు విజయవంతంగా నమోదైంది!',
      'confirmed.another':   'మరొక ఓటరును ధృవీకరించండి',
    }
  };

  var LANG_LABELS = { en: 'EN', ta: 'TA', hi: 'HI', te: 'TE' };

  function applyLanguage(lang) {
    if (!translations[lang]) lang = 'en';
    var dict = translations[lang];
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      if (dict[key] !== undefined) {
        // Preserve inner HTML with icons — only replace text nodes
        var icon = el.querySelector('i');
        if (icon) {
          // Element has an icon child — update only the trailing text node
          var text = dict[key];
          var nodes = el.childNodes;
          var found = false;
          for (var i = nodes.length - 1; i >= 0; i--) {
            if (nodes[i].nodeType === Node.TEXT_NODE) {
              nodes[i].textContent = ' ' + text;
              found = true;
              break;
            }
          }
          if (!found) el.appendChild(document.createTextNode(' ' + text));
        } else {
          el.textContent = dict[key];
        }
      }
    });
    localStorage.setItem('sg-lang', lang);
    var label = document.getElementById('langLabel');
    if (label) label.textContent = LANG_LABELS[lang] || lang.toUpperCase();
  }

  // Init on DOM ready
  document.addEventListener('DOMContentLoaded', function () {
    var saved = localStorage.getItem('sg-lang') || 'en';
    applyLanguage(saved);

    // Wire dropdown items
    document.querySelectorAll('[data-lang]').forEach(function (el) {
      el.addEventListener('click', function (e) {
        e.preventDefault();
        applyLanguage(el.getAttribute('data-lang'));
      });
    });
  });
})();

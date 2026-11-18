"""
Bilingual Dictionary for Smart Virtual Queue Management System.
Allows displaying clean English by default, while offering a clear Hindi switch.
"""

TRANSLATIONS = {
    "en": {
        "page_suffix": "Smart Virtual Queue System",
        "brand_name": "Smart Virtual Queue",
        "brand_sub": "Outpatient Healthcare Portal",
        "nav_home": "Home",
        "nav_register": "Register Patient",
        "nav_patient": "My Token",
        "nav_history": "Queue History",
        "nav_admin": "Admin Desk",
        
        # Banner asking about Hindi
        "lang_ask_text": "क्या आप इस पोर्टल को <strong>हिंदी</strong> में देखना चाहते हैं?",
        "lang_switch_btn": "हिंदी में बदलें (Switch to Hindi) →",
        "lang_switch_target": "hi",
        
        # Hero
        "hero_badge": "✓ Live Hospital Queue Management",
        "hero_title": "Hold Your Place in Line Without Waiting in Crowds.",
        "hero_subtitle": "Get an instant digital token for your department from your phone or kiosk. Monitor live queue position and estimated waiting time in real time.",
        "btn_join_queue": "Join Queue / Take Token →",
        "btn_track_existing": "Track Existing Token",
        
        # Departments section
        "section_dept_title": "Specialty Departments",
        "section_dept_desc": "Each medical specialty manages its own dedicated virtual line. Choose your clinic below to register.",
        "meta_doctor": "Doctor",
        "meta_location": "Location",
        "meta_now_serving": "Now Serving",
        "meta_in_waiting": "In Waiting",
        "meta_est_wait": "Est. Wait",
        "btn_take_token": "Take Token →",
        "min_unit": "min",
        "patient_unit": "patient(s)",
        
        # How it works
        "section_how_title": "How the Virtual Queue Works",
        "section_how_desc": "Three simple steps to visit your doctor without sitting in crowded waiting halls.",
        "step_1_title": "Register Patient Details",
        "step_1_desc": "Enter your full name and 10-digit mobile number, then select the department you wish to visit.",
        "step_2_title": "Get Digital Token",
        "step_2_desc": "Receive a department-specific token number (e.g. CAR-002) along with live queue count and wait time.",
        "step_3_title": "Walk In When Called",
        "step_3_desc": "Relax comfortably. Keep your tracker open and walk to the designated consultation room when your token is called.",

        # Registration page
        "reg_title": "Patient Queue Registration",
        "reg_subtitle": "Fill in the details below to receive your department-wise queue token.",
        "field_name": "Patient Full Name",
        "field_name_hint": "(Letters and spaces only)",
        "field_name_placeholder": "e.g. Rahul Sharma",
        "field_mobile": "Mobile Number",
        "field_mobile_hint": "(10 digits)",
        "field_mobile_placeholder": "e.g. 9876543210",
        "field_dept": "Select Department",
        "avg_visit": "Avg ~{m} min/visit",
        "btn_submit_reg": "Generate Token & Join Queue →",

        # Patient tracker page
        "track_page_title": "Patient Token Tracking",
        "track_page_subtitle": "Enter your Token Number or Registered Mobile Number to view your live queue position.",
        "track_token_field": "Token Number",
        "track_token_placeholder": "e.g. CAR-002 or GEN-001",
        "track_or": "— OR —",
        "track_mobile_field": "Mobile Number",
        "track_mobile_placeholder": "10-digit registered mobile number",
        "btn_track_search": "Search & Track Token →",
        "no_token_prompt": "Don't have a token yet?",
        "btn_register_new": "Register for a New Token",
        "serving_alert_title": "Attention {name}: It is Your Turn!",
        "serving_alert_desc": "Your token {code} is now called. Please proceed immediately to {room} for your consultation with {doctor}.",
        "metric_pos": "Queue Position",
        "metric_ahead": "Patients Ahead",
        "metric_wait": "Estimated Wait",
        "label_patient_name": "Patient Name",
        "label_mobile": "Contact Mobile",
        "label_now_serving": "Now Serving at Desk",
        "label_issued": "Token Issued",
        "label_status": "Status",
        "btn_refresh": "↻ Refresh Live Position",
        "btn_register_another": "Register Another Patient",
        "btn_cancel_token": "Cancel My Token",
        "cancel_confirm": "Are you sure you want to cancel your token? You will lose your position in line.",
        "auto_refresh_notice": "ⓘ This page automatically updates every 25 seconds. Keep this tab open on your phone or device.",

        # Statuses
        "status_waiting": "Waiting",
        "status_serving": "Now Serving",
        "status_completed": "Completed",
        "status_skipped": "Skipped",
        "status_cancelled": "Cancelled",

        # History page
        "hist_title": "Queue History & Records",
        "hist_subtitle": "Search previous and today's outpatient tokens by patient mobile number or token code.",
        "hist_search_placeholder": "Search by mobile number, token code (e.g. CAR-001), or patient name...",
        "btn_search": "Search",
        "btn_clear": "Clear",
        "th_token": "Token",
        "th_patient": "Patient Name",
        "th_mobile": "Mobile",
        "th_dept": "Department",
        "th_time": "Time Joined",
        "th_status": "Status",
        "th_action": "Action",
        "btn_view_token": "View Token",
        "no_records": "No records found matching your search.",

        # Admin Login
        "login_title": "Admin Desk Sign In",
        "login_subtitle": "Sign in to manage queues, call next patients, and review hospital analytics.",
        "field_username": "Username",
        "field_password": "Password",
        "btn_login": "Enter Admin Dashboard →",
        "demo_creds": "Demo Administrator Credentials:",

        # Admin Dashboard
        "admin_title": "Admin Queue Desk",
        "admin_subtitle": "Operator: Dr. Administrator • Department Controls • Live Queue Feeds",
        "btn_signout": "Sign Out",
        "kpi_registered": "Registered Patients",
        "kpi_waiting": "Waiting in Line",
        "kpi_serving": "Being Served Now",
        "kpi_completed": "Completed Today",
        "kpi_skipped": "Skipped Tokens",
        "counter_status": "Counter Status",
        "counter_free": "Free / Available",
        "counter_free_desc": "No patient is currently at the desk for this view.",
        "currently_at_desk": "Currently at Desk",
        "btn_call_next": "▶ Call Next",
        "btn_skip": "⏭ Skip Token",
        "btn_complete": "✓ Complete Service",
        "instructions_title": "Desk Operator Instructions",
        "instruction_1": "• <strong>Call Next:</strong> Finishes any consultation currently at desk, then calls the next waiting patient.",
        "instruction_2": "• <strong>Skip Token:</strong> If patient is absent when called, moves them to Skipped and calls next.",
        "instruction_3": "• <strong>Complete Service:</strong> Marks visit done and frees the consultation room.",
        "active_control": "Active Control:",
        "queue_records_title": "Department Queue Records",
        "queue_records_subtitle": "Manage real-time outpatient tokens for each specialty.",
        "all_depts": "All Departments",
        "btn_filter": "Filter",
        "patient_view": "Patient View ↗",

        # Footer
        "footer_about": "A digital outpatient queuing solution designed for modern hospitals and healthcare centers. Reduces corridor congestion, manages wait times transparently, and provides automated department-wise tokens.",
        "footer_specialties": "Specialties",
        "footer_staff": "Staff & Desk",
    },
    "hi": {
        "page_suffix": "स्मार्ट वर्चुअल कतार प्रणाली",
        "brand_name": "स्मार्ट वर्चुअल कतार",
        "brand_sub": "ओपीडी स्वास्थ्य सेवा पोर्टल",
        "nav_home": "मुख्य पृष्ठ",
        "nav_register": "मरीज पंजीकरण",
        "nav_patient": "मेरा टोकन",
        "nav_history": "कतार इतिहास",
        "nav_admin": "एडमिन डेस्क",
        
        # Banner asking about English
        "lang_ask_text": "Prefer viewing this portal in <strong>English</strong>?",
        "lang_switch_btn": "Switch to English →",
        "lang_switch_target": "en",
        
        # Hero
        "hero_badge": "✓ लाइव अस्पताल कतार प्रबंधन प्रणाली",
        "hero_title": "भीड़ में खड़े रहे बिना लाइन में अपनी जगह सुरक्षित रखें।",
        "hero_subtitle": "अपने विभाग के लिए अपने मोबाइल या कियोस्क से तुरंत डिजिटल टोकन लें। घर या वेटिंग रूम में बैठकर कतार की स्थिति और प्रतीक्षा समय देखें।",
        "btn_join_queue": "टोकन लें / कतार में जुड़ें →",
        "btn_track_existing": "मौजूदा टोकन ट्रैक करें",
        
        # Departments section
        "section_dept_title": "विशेषज्ञ चिकित्सा विभाग",
        "section_dept_desc": "प्रत्येक चिकित्सा विभाग की अपनी समर्पित वर्चुअल कतार है। पंजीकरण के लिए नीचे अपना विभाग चुनें।",
        "meta_doctor": "डॉक्टर",
        "meta_location": "स्थान",
        "meta_now_serving": "अभी चल रहा टोकन",
        "meta_in_waiting": "कतार में प्रतीक्षारत",
        "meta_est_wait": "अनुमानित समय",
        "btn_take_token": "टोकन लें →",
        "min_unit": "मिनट",
        "patient_unit": "मरीज",
        
        # How it works
        "section_how_title": "कतार प्रणाली कैसे काम करती है?",
        "section_how_desc": "भीड़ भरे वेटिंग हॉल में बैठे बिना डॉक्टर से परामर्श लेने के तीन आसान चरण।",
        "step_1_title": "मरीज की जानकारी भरें",
        "step_1_desc": "अपना पूरा नाम और 10-अंकों का मोबाइल नंबर दर्ज करें, फिर उस विभाग को चुनें जिसमें आपको दिखाना है।",
        "step_2_title": "डिजिटल टोकन प्राप्त करें",
        "step_2_desc": "विभाग-विशिष्ट टोकन नंबर (जैसे CAR-002) के साथ कतार में अपनी स्थिति और अनुमानित समय देखें।",
        "step_3_title": "नंबर आने पर डॉक्टर से मिलें",
        "step_3_desc": "आराम से प्रतीक्षा करें। टोकन पुकारे जाने पर सीधे निर्धारित परामर्श कक्ष में उपस्थित हों।",

        # Registration page
        "reg_title": "मरीज कतार पंजीकरण",
        "reg_subtitle": "विभाग टोकन प्राप्त करने के लिए कृपया नीचे अपना विवरण भरें।",
        "field_name": "मरीज का पूरा नाम",
        "field_name_hint": "(केवल अक्षर और स्पेस)",
        "field_name_placeholder": "जैसे: राहुल शर्मा",
        "field_mobile": "मोबाइल नंबर",
        "field_mobile_hint": "(10 अंक)",
        "field_mobile_placeholder": "जैसे: 9876543210",
        "field_dept": "विभाग का चयन करें",
        "avg_visit": "औसत समय ~{m} मिनट/मरीज",
        "btn_submit_reg": "टोकन बनाएं और कतार में जुड़ें →",

        # Patient tracker page
        "track_page_title": "मरीज टोकन ट्रैकिंग",
        "track_page_subtitle": "कतार में अपनी लाइव स्थिति देखने के लिए अपना टोकन नंबर या मोबाइल नंबर दर्ज करें।",
        "track_token_field": "टोकन नंबर",
        "track_token_placeholder": "जैसे: CAR-002 या GEN-001",
        "track_or": "— अथवा —",
        "track_mobile_field": "मोबाइल नंबर",
        "track_mobile_placeholder": "10-अंकों का पंजीकृत मोबाइल नंबर",
        "btn_track_search": "टोकन खोजें और ट्रैक करें →",
        "no_token_prompt": "क्या आपके पास टोकन नहीं है?",
        "btn_register_new": "नया टोकन प्राप्त करें",
        "serving_alert_title": "ध्यान दें {name}: आपकी बारी आ गई है!",
        "serving_alert_desc": "आपका टोकन {code} बुलाया गया है। कृपया {doctor} से परामर्श के लिए तुरंत {room} में उपस्थित हों।",
        "metric_pos": "कतार में स्थान",
        "metric_ahead": "आगे मरीज",
        "metric_wait": "अनुमानित समय",
        "label_patient_name": "मरीज का नाम",
        "label_mobile": "संपर्क मोबाइल",
        "label_now_serving": "काउंटर पर अभी चल रहा टोकन",
        "label_issued": "टोकन जारी समय",
        "label_status": "स्थिति",
        "btn_refresh": "↻ लाइव स्थिति रीफ्रेश करें",
        "btn_register_another": "दूसरे मरीज का पंजीकरण करें",
        "btn_cancel_token": "मेरा टोकन रद्द करें",
        "cancel_confirm": "क्या आप सचमुच अपना टोकन रद्द करना चाहते हैं? आप कतार में अपनी जगह खो देंगे।",
        "auto_refresh_notice": "ⓘ यह पेज हर 25 सेकंड में अपने आप अपडेट होता है। इसे अपने फोन पर खुला रखें।",

        # Statuses
        "status_waiting": "प्रतीक्षारत",
        "status_serving": "उपचार में (काउंटर पर जाएं)",
        "status_completed": "पूर्ण हुआ",
        "status_skipped": "छूटा हुआ",
        "status_cancelled": "रद्द हुआ",

        # History page
        "hist_title": "कतार इतिहास और रिकॉर्ड",
        "hist_subtitle": "मोबाइल नंबर या टोकन कोड से पिछले और आज के ओपीडी टोकन खोजें।",
        "hist_search_placeholder": "मोबाइल नंबर, टोकन कोड (जैसे CAR-001) या मरीज के नाम से खोजें...",
        "btn_search": "खोजें",
        "btn_clear": "साफ़ करें",
        "th_token": "टोकन",
        "th_patient": "मरीज का नाम",
        "th_mobile": "मोबाइल",
        "th_dept": "विभाग",
        "th_time": "जुड़ने का समय",
        "th_status": "स्थिति",
        "th_action": "कार्य",
        "btn_view_token": "टोकन देखें",
        "no_records": "आपकी खोज से मेल खाता कोई रिकॉर्ड नहीं मिला।",

        # Admin Login
        "login_title": "एडमिन डेस्क लॉगिन",
        "login_subtitle": "कतार प्रबंधन, अगले मरीज को बुलाने और अस्पताल रिपोर्ट के लिए लॉगिन करें।",
        "field_username": "यूज़रनेम",
        "field_password": "पासवर्ड",
        "btn_login": "एडमिन डैशबोर्ड में प्रवेश करें →",
        "demo_creds": "डेमो एडमिनिस्ट्रेटर लॉगिन जानकारी:",

        # Admin Dashboard
        "admin_title": "एडमिन कतार डेस्क",
        "admin_subtitle": "ऑपरेटर: डॉ. एडमिनिस्ट्रेटर • विभाग नियंत्रण • लाइव कतार प्रबंधन",
        "btn_signout": "लॉग आउट",
        "kpi_registered": "कुल पंजीकृत मरीज",
        "kpi_waiting": "लाइन में प्रतीक्षारत",
        "kpi_serving": "अभी सेवा में",
        "kpi_completed": "आज पूर्ण हुए",
        "kpi_skipped": "छोड़े गए टोकन",
        "counter_status": "काउंटर स्थिति",
        "counter_free": "उपलब्ध / खाली",
        "counter_free_desc": "वर्तमान में इस दृश्य में कोई मरीज काउंटर पर नहीं है।",
        "currently_at_desk": "काउंटर पर अभी",
        "btn_call_next": "▶ अगला मरीज बुलाएं",
        "btn_skip": "⏭ टोकन छोड़ें",
        "btn_complete": "✓ सेवा पूर्ण करें",
        "instructions_title": "डेस्क ऑपरेटर निर्देश",
        "instruction_1": "• <strong>अगला मरीज:</strong> वर्तमान परामर्श समाप्त करता है और कतार से अगले प्रतीक्षारत मरीज को बुलाता है।",
        "instruction_2": "• <strong>टोकन छोड़ें:</strong> यदि मरीज बुलाने पर उपस्थित नहीं है, तो उसे 'छूटा हुआ' चिन्हित करता है।",
        "instruction_3": "• <strong>सेवा पूर्ण:</strong> परामर्श समाप्त करता है और डॉक्टर के कमरे को खाली चिन्हित करता है।",
        "active_control": "सक्रिय नियंत्रण:",
        "queue_records_title": "विभाग कतार रिकॉर्ड",
        "queue_records_subtitle": "प्रत्येक विशेषता के लिए वास्तविक समय ओपीडी टोकन प्रबंधित करें।",
        "all_depts": "सभी विभाग",
        "btn_filter": "फ़िल्टर करें",
        "patient_view": "मरीज दृश्य ↗",

        # Footer
        "footer_about": "आधुनिक अस्पतालों और स्वास्थ्य केंद्रों के लिए डिज़ाइन की गई एक डिजिटल ओपीडी कतार प्रणाली। गलियारों में भीड़ कम करती है और पारदर्शी प्रतीक्षा समय प्रदान करती है।",
        "footer_specialties": "विभाग सूची",
        "footer_staff": "स्टाफ एवं डेस्क",
    }
}

DEPARTMENTS_I18N = {
    "en": {
        "GEN": {
            "name": "General Medicine",
            "doctor": "Dr. Sarah Jenkins (MBBS, MD)",
            "room": "Room 101, Ground Floor",
            "description": "General consultations, seasonal infections, health checkups, and prescription renewals.",
        },
        "CAR": {
            "name": "Cardiology",
            "doctor": "Dr. Robert Chen (DM Cardiology)",
            "room": "Room 204, Level 2",
            "description": "Heart assessments, ECG reviews, blood pressure management, and cardiac follow-ups.",
        },
        "ORT": {
            "name": "Orthopedics",
            "doctor": "Dr. Anita Desai (MS Ortho)",
            "room": "Room 108, Level 1",
            "description": "Joint pains, spine issues, bone fractures, posture checks, and sports injuries.",
        },
        "DER": {
            "name": "Dermatology",
            "doctor": "Dr. Marcus Vance (MD Dermatology)",
            "room": "Room 210, Level 2",
            "description": "Skin health, rashes, hair and scalp treatments, acne, and allergy evaluations.",
        },
    },
    "hi": {
        "GEN": {
            "name": "सामान्य चिकित्सा विभाग",
            "doctor": "डॉ. सारा जेनकिंस (एमबीबीएस, एमडी)",
            "room": "कमरा 101, भूतल",
            "description": "सामान्य स्वास्थ्य जांच, मौसमी बुखार, सर्दी-खांसी और दवा परामर्श।",
        },
        "CAR": {
            "name": "हृदय रोग विभाग",
            "doctor": "डॉ. रॉबर्ट चेन (डीएम कार्डियोलॉजी)",
            "room": "कमरा 204, दूसरी मंजिल",
            "description": "दिल की जांच, ईसीजी, उच्च रक्तचाप और हृदय रोग परामर्श।",
        },
        "ORT": {
            "name": "हड्डी रोग विभाग",
            "doctor": "डॉ. अनिता देसाई (एमएस ऑर्थो)",
            "room": "कमरा 108, पहली मंजिल",
            "description": "जोड़ों का दर्द, रीढ़ की समस्या, हड्डी का फ्रैक्चर और मोच का इलाज।",
        },
        "DER": {
            "name": "त्वचा रोग विभाग",
            "doctor": "डॉ. मार्कस वेंस (एमडी डर्मेटोलॉजी)",
            "room": "कमरा 210, दूसरी मंजिल",
            "description": "त्वचा की एलर्जी, दाद, मुंहासे, बाल और त्वचा संबंधी समस्याओं का इलाज।",
        },
    }
}


def get_t(lang="en"):
    """Returns translation dictionary for language code."""
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"])


def get_dept_i18n(code, lang="en"):
    """Returns localized department details."""
    lang_dict = DEPARTMENTS_I18N.get(lang, DEPARTMENTS_I18N["en"])
    return lang_dict.get(code, DEPARTMENTS_I18N["en"].get(code, {}))

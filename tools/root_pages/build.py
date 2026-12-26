#!/usr/bin/env python3
"""Makes the public pages of kampus-link.com: home + FAQ in Arabic, French, English, robots.txt, sitemap.xml, llms.txt.

  python tools/root_pages/build.py C:/path/to/kampuslinkapp/web

kampus-link.com is served from the web/ folder of the repo kampuslinkapp (Cloudflare builds its main branch).
Never edit the made pages by hand: change this file, run it, then open a PR in kampuslinkapp.

WHEN A NEW STREAM OPENS FOR STUDENTS: change ONLY the line OPEN below ('GE' = management and economics,
'LP' = literature and philosophy), then run the command above. Every page, the FAQ and llms.txt follow.
Arabic and French texts: NEEDS NATIVE CHECK. True facts only: no user numbers, no ratings, no names.
"""
import html
import json
import sys
from pathlib import Path

OPEN = ['SE', 'M', 'TM']  # <- the one line to change: add 'GE' or 'LP' only on the day students can open it
CHANGED = '2026-12-26'    # date of the last real text change (sitemap)

ROOT = 'https://kampus-link.com'
LEGAL = 'https://site.kampus-link.com'
PLAY = 'https://play.google.com/store/apps/details?id=com.kampuslink.kampuslink'
MAIL = 'kampuslink.team@kampus-link.com'
HOME = {'ar': '/', 'fr': '/fr/', 'en': '/en/'}
FAQ = {'ar': '/faq/', 'fr': '/fr/faq/', 'en': '/en/faq/'}
FILES = {'/': 'landing.html', '/fr/': 'fr/index.html', '/en/': 'en/index.html',
         '/faq/': 'faq/index.html', '/fr/faq/': 'fr/faq/index.html', '/en/faq/': 'en/faq/index.html'}
LANG_NAME = {'ar': 'العربية', 'fr': 'Français', 'en': 'English'}
LOCALE = {'ar': 'ar_DZ', 'fr': 'fr_DZ', 'en': 'en_US'}

STREAMS = {
    'SE': {'ar': 'علوم تجريبية', 'fr': 'Sciences expérimentales', 'en': 'Experimental sciences'},
    'M': {'ar': 'رياضيات', 'fr': 'Mathématiques', 'en': 'Mathematics'},
    'TM': {'ar': 'تقني رياضي', 'fr': 'Techniques mathématiques', 'en': 'Technical mathematics'},
    'GE': {'ar': 'تسيير واقتصاد', 'fr': 'Gestion et économie', 'en': 'Management and economics'},
    'LP': {'ar': 'آداب وفلسفة', 'fr': 'Lettres et philosophie', 'en': 'Literature and philosophy'},
}
SUBJECT = {
    'svt': {'ar': 'علوم الطبيعة والحياة', 'fr': 'Sciences naturelles (SVT)', 'en': 'Natural sciences'},
    'math': {'ar': 'الرياضيات', 'fr': 'Mathématiques', 'en': 'Mathematics'},
    'phys': {'ar': 'العلوم الفيزيائية (فيزياء وكيمياء)', 'fr': 'Physique et chimie', 'en': 'Physics and chemistry'},
    'eco': {'ar': 'الاقتصاد والمناجمنت، المحاسبة، القانون', 'fr': 'Économie et management, comptabilité, droit',
            'en': 'Economics and management, accounting, law'},
}
# main subjects shown per stream; every stream also has the COMMON ones
MAIN = {'SE': ['svt', 'math', 'phys'], 'M': ['math', 'phys', 'svt'], 'TM': ['math', 'phys'],
        'GE': ['eco', 'math'], 'LP': []}  # check the real subject list before opening GE or LP
COMMON = {'ar': 'الفلسفة، اللغة العربية، الفرنسية، الإنجليزية، التاريخ والجغرافيا',
          'fr': 'Philosophie, arabe, français, anglais, histoire-géographie',
          'en': 'Philosophy, Arabic, French, English, history and geography'}


def names(lang, codes):
    n = [STREAMS[c][lang] for c in codes]
    if lang == 'ar':
        return ' و'.join(['، '.join(n[:-1]), n[-1]]) if len(n) > 1 else n[0]
    return ', '.join(n[:-1]) + (' et ' if lang == 'fr' else ' and ') + n[-1] if len(n) > 1 else n[0]


T = {
    'ar': {
        'title': 'فهمت: تطبيق مجاني لمراجعة بكالوريا 2027 في الجزائر | Fhemt',
        'desc': 'حضّر بكالوريا 2027 مع فهمت (Fhemt): دروس قصيرة، تمارين، بطاقات مراجعة وبكالوريا تجريبية حسب شعبتك. '
                'مجاني، بدون إعلانات، ويعمل دون إنترنت.',
        'h1': 'راجع للبكالوريا، قليلًا كل يوم',
        'lede': 'فهمت (Fhemt) تطبيق مجاني لتلاميذ السنة الثالثة ثانوي في الجزائر. دروس قصيرة وتمارين وبطاقات مراجعة '
                'تساعدك على فهم دروسك، وليس حفظها فقط.',
        'play': 'حمّل التطبيق من Google Play', 'web': 'افتح في المتصفح',
        'tags': ['مجاني', 'بدون إعلانات', 'يعمل دون إنترنت'],
        'what': 'ماذا تجد في فهمت؟',
        'features': [
            ('دروس قصيرة', 'فكرة واحدة في كل مرة، مع أمثلة ورسومات، فصلًا بفصل حسب البرنامج الجزائري.'),
            ('تمارين مع الشرح', 'أسئلة وتمارين تشرح لك الأخطاء الشائعة وطريقة الحل.'),
            ('بطاقات مراجعة', 'ما أخطأت فيه يعود إليك قريبًا، وما تعرفه يعود لاحقًا.'),
            ('بكالوريا تجريبية', 'مواضيع على نمط البكالوريا مع التصحيح.'),
            ('خطة لكل يوم', 'مراجعة، ثم تدريب على نقاط ضعفك، ثم شيء جديد.'),
            ('خمسة أسئلة في اليوم', 'Daily 5: دقائق قليلة لتحافظ على عادة المراجعة.')],
        'streams': 'الشعب والمواد', 'sintro': 'الشعب المتوفرة اليوم في التطبيق:', 'common': 'وفي كل شعبة أيضًا',
        'soon': 'الشعب الأخرى غير متوفرة بعد.',
        'safe': 'مجاني وآمن للتلاميذ',
        'safelist': ['التطبيق مجاني وبدون إعلانات.', 'لا توجد دردشة مع الغرباء.',
                     'اسمك الحقيقي وبريدك الإلكتروني لا يظهران للتلاميذ الآخرين.',
                     'حمّل دروسك مرة واحدة، ثم راجع دون إنترنت.',
                     'واجهة التطبيق بالعربية والفرنسية والإنجليزية.'],
        'indep': 'فهمت تطبيق مستقل. لا علاقة له بوزارة التربية الوطنية ولا بالديوان الوطني للامتحانات والمسابقات '
                 'ولا بأي مؤسسة تعليمية.',
        'faq': 'أسئلة شائعة', 'faqtitle': 'أسئلة شائعة عن تطبيق فهمت لبكالوريا 2027 | Fhemt',
        'faqdesc': 'هل فهمت مجاني؟ ما هي الشعب والمواد المتوفرة؟ هل يعمل دون إنترنت؟ أجوبة قصيرة وواضحة عن تطبيق فهمت (Fhemt) '
                   'لمراجعة البكالوريا في الجزائر.',
        'home': 'الرئيسية', 'blog': 'المدونة', 'privacy': 'سياسة الخصوصية', 'terms': 'الشروط', 'rules': 'قواعد الاستخدام',
        'delete': 'حذف الحساب', 'allfaq': 'كل الأسئلة', 'was': 'كان اسمه KampusLink من قبل.',
        'shot': 'شاشة تطبيق فهمت: خطة اليوم', 'langs': 'اللغات',
        'qa': [
            ('ما هو فهمت؟', 'فهمت (Fhemt) تطبيق مراجعة لتلاميذ السنة الثالثة ثانوي في الجزائر الذين يحضّرون بكالوريا 2027. '
             'فيه دروس قصيرة، تمارين، بطاقات مراجعة، أسئلة يومية وبكالوريا تجريبية.'),
            ('هل فهمت مجاني؟', 'نعم. التطبيق مجاني وبدون إعلانات.'),
            ('ما هي الشعب المتوفرة؟', 'الشعب المتوفرة اليوم: {open}. الشعب الأخرى غير متوفرة بعد.'),
            ('ما هي المواد المتوفرة؟', 'المواد العلمية حسب شعبتك (الرياضيات، العلوم الفيزيائية، علوم الطبيعة والحياة)، إضافة إلى '
             'الفلسفة، العربية، الفرنسية، الإنجليزية، والتاريخ والجغرافيا.'),
            ('هل يعمل التطبيق دون إنترنت؟', 'نعم. حمّل دروسك مرة واحدة، ثم راجع دون اتصال. يُحفظ تقدّمك في حسابك عند عودة الإنترنت.'),
            ('على أي هاتف يعمل؟', 'يعمل على هواتف Android من Google Play. يمكنك أيضًا فتحه في المتصفح على kampus-link.com.'),
            ('هل مواضيع البكالوريا التجريبية رسمية؟', 'لا. هي مواضيع للتدريب على نمط البكالوريا، وليست مواضيع رسمية. فهمت تطبيق مستقل '
             'ولا علاقة له بوزارة التربية الوطنية ولا بالديوان الوطني للامتحانات والمسابقات.'),
            ('هل يرى التلاميذ الآخرون اسمي؟', 'لا. يرون اسم المستخدم فقط. اسمك الحقيقي وبريدك الإلكتروني لا يظهران لهم، '
             'ولا توجد دردشة مع الغرباء.'),
            ('ما هو KampusLink؟', 'هو الاسم القديم لتطبيق فهمت. لذلك ما زال هذا الاسم في عنوان الموقع.'),
            ('كيف أحذف حسابي؟', 'من التطبيق: حسابي، ثم الإعدادات، ثم حذف الحساب. ويمكنك أيضًا أن تراسلنا على ' + MAIL + '.'),
        ]},
    'fr': {
        'title': 'Fhemt : réviser le Bac 2027 en Algérie, appli gratuite',
        'desc': 'Prépare le Bac 2027 avec Fhemt (فهمت) : cours courts, exercices, cartes mémo et bacs blancs selon ta filière. '
                'Gratuit, sans publicité, même hors ligne.',
        'h1': 'Révise le bac, un peu chaque jour',
        'lede': "Fhemt (فهمت, « j'ai compris ») est une application gratuite pour les élèves de 3AS en Algérie. Des cours courts, "
                "des exercices et des cartes de révision pour comprendre tes cours, pas seulement les apprendre par cœur.",
        'play': "Télécharger sur Google Play", 'web': 'Ouvrir dans le navigateur',
        'tags': ['Gratuit', 'Sans publicité', 'Marche hors ligne'],
        'what': 'Que trouves-tu dans Fhemt ?',
        'features': [
            ('Cours courts', 'Une idée à la fois, avec des exemples et des schémas, chapitre par chapitre selon le programme algérien.'),
            ('Exercices expliqués', 'Des questions et des exercices qui expliquent les erreurs fréquentes et la méthode.'),
            ('Cartes de révision', 'Ce que tu rates revient vite. Ce que tu connais revient plus tard.'),
            ('Bacs blancs', 'Des sujets dans le style du bac, avec la correction.'),
            ('Un plan chaque jour', 'De la révision, un entraînement sur tes points faibles, puis du nouveau.'),
            ('Cinq questions par jour', "Daily 5 : quelques minutes pour garder l'habitude.")],
        'streams': 'Filières et matières', 'sintro': "Les filières disponibles aujourd'hui dans l'application :",
        'common': 'Et dans chaque filière', 'soon': 'Les autres filières ne sont pas encore disponibles.',
        'safe': 'Gratuit et sûr pour les élèves',
        'safelist': ["L'application est gratuite et sans publicité.", 'Pas de discussion avec des inconnus.',
                     'Ton vrai nom et ton e-mail ne sont pas montrés aux autres élèves.',
                     'Télécharge tes cours une fois, puis révise sans internet.',
                     "L'application est en arabe, en français et en anglais."],
        'indep': "Fhemt est indépendant. L'application n'est liée ni au ministère de l'Éducation nationale, ni à l'ONEC, "
                 "ni à un établissement scolaire.",
        'faq': 'Questions fréquentes', 'faqtitle': "Questions fréquentes sur Fhemt, l'appli du Bac 2027 en Algérie",
        'faqdesc': 'Fhemt est-il gratuit ? Quelles filières et quelles matières ? Marche-t-il hors ligne ? Des réponses courtes '
                   'sur l’application de révision du bac algérien.',
        'home': 'Accueil', 'blog': 'Blog', 'privacy': 'Confidentialité', 'terms': 'Conditions', 'rules': 'Règles de la communauté',
        'delete': 'Supprimer le compte', 'allfaq': 'Toutes les questions', 'was': "S'appelait KampusLink avant.",
        'shot': "Écran de l'application Fhemt : le plan du jour", 'langs': 'Langues',
        'qa': [
            ("Qu'est-ce que Fhemt ?", "Fhemt (فهمت) est une application de révision pour les élèves de 3AS en Algérie qui préparent le "
             "bac 2027. Elle propose des cours courts, des exercices, des cartes de révision, des questions chaque jour et des bacs blancs."),
            ('Fhemt est-il gratuit ?', "Oui. L'application est gratuite et sans publicité."),
            ('Quelles filières sont disponibles ?', "Aujourd'hui : {open}. Les autres filières ne sont pas encore disponibles."),
            ('Quelles matières sont disponibles ?', 'Les matières scientifiques de ta filière (mathématiques, physique et chimie, sciences '
             'naturelles), ainsi que la philosophie, l’arabe, le français, l’anglais et l’histoire-géographie.'),
            ("L'application marche-t-elle sans internet ?", 'Oui. Télécharge tes cours une fois, puis révise hors ligne. Ta progression est '
             'enregistrée dans ton compte quand tu te reconnectes.'),
            ('Sur quel téléphone ?', "Sur les téléphones Android, avec Google Play. Tu peux aussi l'ouvrir dans le navigateur sur "
             "kampus-link.com."),
            ('Les bacs blancs sont-ils des sujets officiels ?', "Non. Ce sont des sujets d'entraînement dans le style du bac, pas des sujets "
             "officiels. Fhemt est indépendant : ni le ministère de l'Éducation nationale ni l'ONEC n'y sont liés."),
            ('Les autres élèves voient-ils mon nom ?', "Non. Ils voient seulement ton pseudo. Ton vrai nom et ton e-mail ne leur sont pas "
             "montrés, et il n'y a pas de discussion avec des inconnus."),
            ("C'est quoi, KampusLink ?", "C'est l'ancien nom de Fhemt. C'est pour cela qu'il reste dans l'adresse du site."),
            ('Comment supprimer mon compte ?', "Dans l'application : Moi, puis Réglages, puis Supprimer le compte. Tu peux aussi nous écrire "
             "à " + MAIL + '.'),
        ]},
    'en': {
        'title': 'Fhemt: free Bac 2027 study app for Algeria',
        'desc': 'Prepare for the Algerian Bac 2027 with Fhemt (فهمت): short lessons, exercises, flashcards and mock exams for your '
                'stream. Free, no ads, works offline.',
        'h1': 'Study for the bac, a little every day',
        'lede': 'Fhemt (فهمت, "I understood") is a free app for 3AS students in Algeria. Short lessons, exercises and flashcards '
                'that help you understand your lessons, not just memorise them.',
        'play': 'Get it on Google Play', 'web': 'Open in the browser',
        'tags': ['Free', 'No ads', 'Works offline'],
        'what': 'What is in Fhemt?',
        'features': [
            ('Short lessons', 'One idea at a time, with examples and pictures, chapter by chapter, following the Algerian programme.'),
            ('Exercises with explanations', 'Questions and exercises that explain the common mistakes and the method.'),
            ('Flashcards', 'What you miss comes back soon. What you know comes back later.'),
            ('Mock exams', 'Papers in the style of the bac, with corrections.'),
            ('A plan for each day', 'Some review, practice on your weak points, then something new.'),
            ('Five questions a day', 'Daily 5: a few minutes to keep the habit.')],
        'streams': 'Streams and subjects', 'sintro': 'Streams you can study in the app today:',
        'common': 'And in every stream', 'soon': 'Other streams are not available yet.',
        'safe': 'Free, and safe for students',
        'safelist': ['The app is free and has no ads.', 'There is no chat with strangers.',
                     'Your real name and email are not shown to other students.',
                     'Download your lessons once, then study without internet.',
                     'The app is in Arabic, French and English.'],
        'indep': 'Fhemt is independent. It is not linked to the Ministry of National Education, the ONEC or any school.',
        'faq': 'Questions and answers', 'faqtitle': 'Questions about Fhemt, the Bac 2027 study app for Algeria',
        'faqdesc': 'Is Fhemt free? Which streams and subjects does it cover? Does it work offline? Short answers about the study app '
                   'for the Algerian bac.',
        'home': 'Home', 'blog': 'Blog', 'privacy': 'Privacy', 'terms': 'Terms', 'rules': 'Community guidelines',
        'delete': 'Delete account', 'allfaq': 'All questions', 'was': 'Formerly KampusLink.',
        'shot': "Fhemt app screen: today's plan", 'langs': 'Languages',
        'qa': [
            ('What is Fhemt?', 'Fhemt (فهمت) is a revision app for 3AS students in Algeria who are preparing for the Bac 2027. It has short '
             'lessons, exercises, flashcards, daily questions and mock exams.'),
            ('Is Fhemt free?', 'Yes. The app is free and has no ads.'),
            ('Which streams are available?', 'Today: {open}. Other streams are not available yet.'),
            ('Which subjects are available?', 'The science subjects of your stream (mathematics, physics and chemistry, natural sciences), plus '
             'philosophy, Arabic, French, English, and history and geography.'),
            ('Does it work without internet?', 'Yes. Download your lessons once, then study offline. Your progress is saved to your account when '
             'you are back online.'),
            ('Which phones does it work on?', 'Android phones, from Google Play. You can also open it in a browser at kampus-link.com.'),
            ('Are the mock exams official papers?', 'No. They are practice papers in the style of the bac, not official papers. Fhemt is '
             'independent and is not linked to the Ministry of National Education or the ONEC.'),
            ('Can other students see my name?', 'No. They only see your username. Your real name and email are not shown to them, and there is '
             'no chat with strangers.'),
            ('What is KampusLink?', 'It is the old name of Fhemt. That is why it is still in the website address.'),
            ('How do I delete my account?', 'In the app: Me, then Settings, then Delete account. You can also write to ' + MAIL + '.'),
        ]},
}

CSS = """:root{--navy:#14213D;--spark:#FFB703;--brand:#3A5CC8;--link:#3556C0;--bg:#F5F6F9;--card:#fff;--text:#1A1C21;--soft:#525764;--line:#DFE2E8}
@media (prefers-color-scheme:dark){:root{--link:#A2B6F2;--bg:#131417;--card:#1A1B1F;--text:#E3E5EA;--soft:#A6AAB3;--line:#2E3036}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:17px/1.7 system-ui,-apple-system,"Segoe UI",Tahoma,Roboto,sans-serif}
.w{max-width:1000px;margin:0 auto;padding:0 18px}a{color:var(--link)}
.top,.hero{background:var(--navy);color:#fff}.top .w{display:flex;flex-wrap:wrap;align-items:center;gap:4px 18px;padding-top:10px;padding-bottom:10px}
.brand{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:700;font-size:1.15rem;margin-inline-end:auto}
.brand b{color:var(--spark)}.top nav{display:flex;flex-wrap:wrap;gap:0 14px}.top nav a{color:#fff;text-decoration:none;font-size:.95rem;padding:10px 2px}
.top a[aria-current]{border-bottom:2px solid var(--spark)}
.hero .w{display:grid;grid-template-columns:1.4fr 1fr;gap:32px;align-items:center;padding-top:36px;padding-bottom:44px}
h1{font-size:clamp(1.8rem,5vw,2.7rem);line-height:1.3;margin:0 0 14px}.lede{font-size:1.1rem;color:#DDE3F0;margin:0 0 18px}
.tags{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:0 0 22px;padding:0}.tags li{border:1px solid var(--spark);color:var(--spark);border-radius:99px;padding:2px 14px;font-size:.92rem}
.btns{display:flex;flex-wrap:wrap;gap:12px}.btn{display:inline-block;border-radius:14px;padding:12px 22px;font-weight:700;text-decoration:none}
.btn.a{background:var(--spark);color:#1B1300}.btn.b{border:1px solid #6B7A9C;color:#fff}
.shot{justify-self:center;width:250px;height:auto;border-radius:20px}
h2{font-size:1.45rem;line-height:1.4;margin:44px 0 14px}h3{font-size:1.08rem;margin:0 0 4px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px}.card p,.card ul{margin:0}.card ul,.plain{padding-inline-start:1.2em}
.soft{color:var(--soft)}details{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:4px 18px;margin:10px 0}summary{cursor:pointer;font-weight:700;padding:10px 0}details p{margin:0 0 14px}
.qa{border-bottom:1px solid var(--line);padding:18px 0}.qa h2{font-size:1.15rem;margin:0 0 4px}.qa p{margin:0}
footer{border-top:1px solid var(--line);margin-top:48px;color:var(--soft);font-size:.92rem}footer .w{padding-top:20px;padding-bottom:36px}footer nav{display:flex;flex-wrap:wrap;gap:4px 18px}footer a{color:var(--soft);padding:6px 0}
@media (max-width:760px){.hero .w,.grid{grid-template-columns:1fr}.hero .w{padding-top:26px}.shot{width:210px}}"""

# Only on "/": app links (#...) and signed-in students go straight to the app (kept from the page of 16 Dec).
TO_APP = """<script>
(function () {
  var h = location.hash || '', signedIn = false;
  try { for (var i = 0; i < localStorage.length; i++) if (/^sb-.*-auth-token$/.test(localStorage.key(i))) { signedIn = true; break; } } catch (e) {}
  if (h.length > 1 || signedIn) location.replace('/app' + location.search + h);
})();
</script>
"""
e = html.escape


def graph(lang, kind):
    t, org = T[lang], {'@id': f'{ROOT}/#org'}
    page = ROOT + (HOME if kind == 'home' else FAQ)[lang]
    g = [{'@type': 'Organization', '@id': f'{ROOT}/#org', 'name': 'Fhemt', 'alternateName': ['فهمت', 'KampusLink'], 'url': f'{ROOT}/',
          'logo': f'{ROOT}/icons/Icon-512.png', 'email': MAIL}]
    if kind == 'home':
        g += [{'@type': 'WebSite', '@id': f'{ROOT}/#website', 'url': f'{ROOT}/', 'name': 'Fhemt', 'alternateName': 'فهمت',
               'inLanguage': ['ar', 'fr', 'en'], 'publisher': org},
              {'@type': 'MobileApplication', '@id': f'{ROOT}/#app', 'name': 'Fhemt', 'alternateName': 'فهمت', 'operatingSystem': 'Android',
               'applicationCategory': 'EducationalApplication', 'description': t['desc'], 'url': page, 'installUrl': PLAY,
               'image': f'{ROOT}/icons/Icon-512.png', 'inLanguage': ['ar', 'fr', 'en'], 'isAccessibleForFree': True,
               'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'DZD'},
               'audience': {'@type': 'EducationalAudience', 'educationalRole': 'student'}, 'publisher': org}]
    else:
        g += [{'@type': 'FAQPage', '@id': page + '#faq', 'url': page, 'name': t['faqtitle'], 'inLanguage': lang, 'publisher': org,
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa(lang)]}]
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, indent=1).replace('</', '<\\/')


def qa(lang):
    return [(q, a.replace('{open}', names(lang, OPEN))) for q, a in T[lang]['qa']]


def page(lang, kind):
    t, urls = T[lang], HOME if kind == 'home' else FAQ
    title, desc, me = (t['title'], t['desc'], urls[lang]) if kind == 'home' else (t['faqtitle'], t['faqdesc'], urls[lang])
    play = f'{PLAY}&hl={lang}'
    alt = ''.join(f'<link rel="alternate" hreflang="{c}" href="{ROOT}{u}">\n' for c, u in [*urls.items(), ('x-default', urls['ar'])])
    langs = ''.join(f'<a href="{u}" lang="{c}" hreflang="{c}"{" aria-current=page" if c == lang else ""}>{LANG_NAME[c]}</a>'
                    for c, u in urls.items())
    if kind == 'home':
        feats = ''.join(f'<div class="card"><h3>{e(a)}</h3><p class="soft">{e(b)}</p></div>\n' for a, b in t['features'])
        cards = ''.join(f'<div class="card"><h3>{e(STREAMS[c][lang])}</h3><ul>'
                        + ''.join(f'<li>{e(SUBJECT[s][lang])}</li>' for s in MAIN[c]) + '</ul></div>\n' for c in OPEN)
        some = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>\n' for q, a in qa(lang)[1:5])
        body = f"""<div class="hero"><div class="w"><div>
<h1>{e(t['h1'])}</h1>
<p class="lede">{e(t['lede'])}</p>
<ul class="tags">{''.join(f'<li>{e(x)}</li>' for x in t['tags'])}</ul>
<div class="btns"><a class="btn a" href="{e(play)}">{e(t['play'])}</a><a class="btn b" href="/app">{e(t['web'])}</a></div>
</div><img class="shot" src="/site/app-{lang}.webp" width="480" height="853" alt="{e(t['shot'])}"></div></div>
<main class="w">
<h2>{e(t['what'])}</h2>
<div class="grid">
{feats}</div>
<h2 id="streams">{e(t['streams'])}</h2>
<p>{e(t['sintro'])}</p>
<div class="grid">
{cards}</div>
<p><strong>{e(t['common'])}{' : ' if lang == 'fr' else ': '}</strong>{e(COMMON[lang])}.</p>
<p class="soft">{e(t['soon'])}</p>
<h2>{e(t['safe'])}</h2>
<ul class="plain">{''.join(f'<li>{e(x)}</li>' for x in t['safelist'])}</ul>
<p class="soft">{e(t['indep'])}</p>
<h2>{e(t['faq'])}</h2>
{some}<p><a href="{FAQ[lang]}">{e(t['allfaq'])}</a></p>
</main>"""
    else:
        body = f"""<main class="w">
<h1 style="margin-top:32px">{e(t['faq'])}</h1>
{''.join(f'<section class="qa"><h2>{e(q)}</h2><p>{e(a)}</p></section>' + chr(10) for q, a in qa(lang))}<p style="margin-top:28px"><a class="btn a" href="{e(play)}">{e(t['play'])}</a></p>
</main>"""
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{ROOT}{me}">
{alt}<!-- Made by kampus-site tools/root_pages/build.py: do not edit by hand. -->
{TO_APP if me == '/' else ''}<meta property="og:type" content="website">
<meta property="og:site_name" content="Fhemt">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{ROOT}{me}">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:image" content="{ROOT}/site/og-{lang}.png">
<meta property="og:image:width" content="1024">
<meta property="og:image:height" content="500">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#14213D">
<link rel="icon" href="/site/logo.svg" type="image/svg+xml">
<style>{CSS}</style>
<script type="application/ld+json">
{graph(lang, kind)}
</script>
</head>
<body>
<header class="top"><div class="w"><a class="brand" href="{HOME[lang]}"><img src="/site/logo.svg" width="38" height="38" alt=""><span>Fhemt <b lang="ar">فهمت</b></span></a>
<nav><a href="{FAQ[lang]}">{e(t['faq'])}</a></nav><nav aria-label="{e(t['langs'])}">{langs}</nav></div></header>
{body}
<footer><div class="w"><nav><a href="{HOME[lang]}">{e(t['home'])}</a><a href="{FAQ[lang]}">{e(t['faq'])}</a><a href="{LEGAL}/blog/">{e(t['blog'])}</a><a href="{LEGAL}/privacy">{e(t['privacy'])}</a><a href="{LEGAL}/terms">{e(t['terms'])}</a><a href="{LEGAL}/community-guidelines">{e(t['rules'])}</a><a href="{LEGAL}/delete-account">{e(t['delete'])}</a></nav>
<p>© 2026 Fhemt. {e(t['was'])} <a href="mailto:{MAIL}" dir="ltr">{MAIL}</a></p></div></footer>
</body>
</html>
"""


def robots():
    bots = ['Googlebot', 'Google-Extended', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot',
            'Claude-User', 'PerplexityBot', 'Perplexity-User', 'Applebot', 'Applebot-Extended']
    return ('# Fhemt (kampus-link.com): search engines and AI assistants are welcome.\nUser-agent: *\nAllow: /\n\n'
            + '\n'.join(f'User-agent: {b}' for b in bots) + f'\nAllow: /\n\nSitemap: {ROOT}/sitemap.xml\n')


def sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for group in (HOME, FAQ):
        links = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{c}" href="{ROOT}{u}"/>'
                        for c, u in [*group.items(), ('x-default', group['ar'])])
        out += [f'  <url>\n    <loc>{ROOT}{u}</loc>\n    <lastmod>{CHANGED}</lastmod>{links}\n  </url>' for u in group.values()]
    return '\n'.join(out + ['</urlset>', ''])


def llms():
    return f"""# Fhemt (فهمت)

> Fhemt (فهمت, Arabic for "I understood"; formerly KampusLink) is a free Android study app for Algerian lycée students (3AS) preparing for the Bac 2027. It has no ads and works offline. It is independent: not linked to any ministry, the ONEC or any school.

- Streams available today: {names('en', OPEN)}. Other streams are not available yet.
- Subjects: mathematics, physics and chemistry, natural sciences (by stream), plus philosophy, Arabic, French, English, history and geography.
- What it has: short lessons, exercises with explanations, flashcards with spaced repetition, a daily plan, five questions a day (Daily 5), a live evening quiz (Night Battle) and mock exams.
- The app is in Arabic, French and English.
- Mock exams are practice papers in the style of the bac, not official papers.

## Pages

- [Arabic home]({ROOT}/)
- [French home]({ROOT}/fr/)
- [English home]({ROOT}/en/)
- [Questions and answers, English]({ROOT}/en/faq/)
- [Questions and answers, Arabic]({ROOT}/faq/)
- [Questions and answers, French]({ROOT}/fr/faq/)
- [Google Play]({PLAY})
- [Privacy policy]({LEGAL}/privacy)
- [Blog]({LEGAL}/blog/)

Contact: {MAIL}
"""


def main(web):
    made = {FILES[u]: page(c, k) for k, g in (('home', HOME), ('faq', FAQ)) for c, u in g.items()}
    made |= {'robots.txt': robots(), 'sitemap.xml': sitemap(), 'llms.txt': llms()}
    for name, text in made.items():
        f = Path(web) / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding='utf-8', newline='\n')
        print(f'{name}: {len(text.encode()) / 1024:.1f} KB')


if __name__ == '__main__':
    if len(sys.argv) != 2 or not (Path(sys.argv[1]) / 'manifest.json').exists():
        sys.exit('Give the web folder of the repo kampuslinkapp, for example: python tools/root_pages/build.py C:/kampuslink-seo-web/web')
    main(sys.argv[1])

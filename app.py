from flask import Flask, render_template, request, jsonify
import sqlite3
import json
import os
import re
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'translator_secret_key_2024'

# Database setup
DATABASE = 'translator.db'

def init_db():
    """Initialize the translator database with translation pairs"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Create translations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS translations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arabic_text TEXT NOT NULL,
            english_text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create translation history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS translation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_text TEXT NOT NULL,
            translated_text TEXT NOT NULL,
            source_lang TEXT NOT NULL,
            target_lang TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert comprehensive translation pairs including Egyptian dialect
    sample_translations = [
        # Basic Greetings - التحيات الأساسية
        ('مرحبا', 'Hello'),
        ('أهلاً وسهلاً', 'Welcome'),
        ('السلام عليكم', 'Peace be upon you'),
        ('وعليكم السلام', 'And upon you peace'),
        ('صباح الخير', 'Good morning'),
        ('صباح النور', 'Good morning (response)'),
        ('مساء الخير', 'Good evening'),
        ('مساء النور', 'Good evening (response)'),
        ('تصبح على خير', 'Good night'),
        ('وأنت بخير', 'And you too (good night response)'),
        
        # Egyptian Dialect Greetings - التحيات باللهجة المصرية
        ('إزيك؟', 'How are you? (Egyptian)'),
        ('إزي الحال؟', 'How are things? (Egyptian)'),
        ('أهلاً بيك', 'Welcome (Egyptian)'),
        ('إزي صحتك؟', 'How is your health? (Egyptian)'),
        ('الحمد لله كويس', 'Thank God, I am fine (Egyptian)'),
        ('ماشي الحال', 'Things are going well (Egyptian)'),
        ('كله تمام', 'Everything is fine (Egyptian)'),
        ('يلا بينا', 'Let\'s go (Egyptian)'),
        
        # Personal Information - المعلومات الشخصية
        ('كيف حالك؟', 'How are you?'),
        ('أنا بخير، شكراً', 'I am fine, thank you'),
        ('ما اسمك؟', 'What is your name?'),
        ('اسمي أحمد', 'My name is Ahmed'),
        ('من أين أنت؟', 'Where are you from?'),
        ('أنا من مصر', 'I am from Egypt'),
        ('أنا من القاهرة', 'I am from Cairo'),
        ('أنا من الإسكندرية', 'I am from Alexandria'),
        ('كم عمرك؟', 'How old are you?'),
        ('أنا عمري عشرون سنة', 'I am twenty years old'),
        ('أين تعيش؟', 'Where do you live?'),
        ('أعيش في القاهرة', 'I live in Cairo'),
        ('ما هو عملك؟', 'What is your job?'),
        ('أنا طبيب', 'I am a doctor'),
        ('أنا مهندس', 'I am an engineer'),
        ('أنا طالب', 'I am a student'),
        ('أنا معلم', 'I am a teacher'),
        
        # Egyptian Dialect Personal - المعلومات الشخصية باللهجة المصرية
        ('إنت منين؟', 'Where are you from? (Egyptian)'),
        ('أنا من مصر', 'I am from Egypt'),
        ('إنت بتشتغل إيه؟', 'What do you work as? (Egyptian)'),
        ('أنا دكتور', 'I am a doctor (Egyptian)'),
        ('أنا مهندس', 'I am an engineer (Egyptian)'),
        ('إنت عندك كام سنة؟', 'How old are you? (Egyptian)'),
        
        # Family - العائلة
        ('هذه عائلتي', 'This is my family'),
        ('أبي', 'My father'),
        ('أمي', 'My mother'),
        ('أخي', 'My brother'),
        ('أختي', 'My sister'),
        ('زوجي', 'My husband'),
        ('زوجتي', 'My wife'),
        ('ابني', 'My son'),
        ('ابنتي', 'My daughter'),
        ('جدي', 'My grandfather'),
        ('جدتي', 'My grandmother'),
        
        # Egyptian Family - العائلة باللهجة المصرية
        ('بابا', 'Dad (Egyptian)'),
        ('ماما', 'Mom (Egyptian)'),
        ('أخويا', 'My brother (Egyptian)'),
        ('أختي', 'My sister (Egyptian)'),
        ('جوزي', 'My husband (Egyptian)'),
        ('مراتي', 'My wife (Egyptian)'),
        ('ولدي', 'My son (Egyptian)'),
        ('بنتي', 'My daughter (Egyptian)'),
        ('جدو', 'Grandpa (Egyptian)'),
        ('تيتة', 'Grandma (Egyptian)'),
        
        # Daily Conversations - المحادثات اليومية
        ('هل تتكلم العربية؟', 'Do you speak Arabic?'),
        ('نعم، أتكلم العربية قليلاً', 'Yes, I speak Arabic a little'),
        ('أريد أن أتعلم الإنجليزية', 'I want to learn English'),
        ('هل يمكنك مساعدتي؟', 'Can you help me?'),
        ('بالطبع، سأساعدك', 'Of course, I will help you'),
        ('أحتاج مساعدة', 'I need help'),
        ('لا أفهم', 'I don\'t understand'),
        ('هل يمكنك التكرار؟', 'Can you repeat?'),
        ('تكلم ببطء من فضلك', 'Speak slowly please'),
        ('ما معنى هذه الكلمة؟', 'What does this word mean?'),
        
        # Egyptian Daily Conversations - المحادثات اليومية باللهجة المصرية
        ('إنت بتتكلم عربي؟', 'Do you speak Arabic? (Egyptian)'),
        ('أيوة، بتكلم عربي شوية', 'Yes, I speak Arabic a little (Egyptian)'),
        ('عايز أتعلم إنجليزي', 'I want to learn English (Egyptian)'),
        ('ممكن تساعدني؟', 'Can you help me? (Egyptian)'),
        ('أكيد، هساعدك', 'Sure, I will help you (Egyptian)'),
        ('محتاج مساعدة', 'I need help (Egyptian)'),
        ('مش فاهم', 'I don\'t understand (Egyptian)'),
        ('ممكن تعيد تاني؟', 'Can you repeat? (Egyptian)'),
        ('اتكلم بالراحة', 'Speak slowly (Egyptian)'),
        ('إيه معنى الكلمة دي؟', 'What does this word mean? (Egyptian)'),
        
        # Food and Dining - الطعام والمطاعم
        ('أنا جائع', 'I am hungry'),
        ('أنا عطشان', 'I am thirsty'),
        ('أين المطعم؟', 'Where is the restaurant?'),
        ('ما هو الطعام المفضل لديك؟', 'What is your favorite food?'),
        ('أحب الكشري', 'I love koshari'),
        ('أريد كوب ماء', 'I want a glass of water'),
        ('الحساب من فضلك', 'The bill please'),
        ('كم يكلف هذا؟', 'How much does this cost?'),
        ('هذا لذيذ جداً', 'This is very delicious'),
        ('أريد أن أطلب الطعام', 'I want to order food'),
        
        # Egyptian Food - الطعام باللهجة المصرية
        ('أنا جعان', 'I am hungry (Egyptian)'),
        ('أنا عطشان', 'I am thirsty (Egyptian)'),
        ('فين المطعم؟', 'Where is the restaurant? (Egyptian)'),
        ('إيه أكلك المفضل؟', 'What is your favorite food? (Egyptian)'),
        ('بحب الكشري', 'I love koshari (Egyptian)'),
        ('عايز كوباية مية', 'I want a glass of water (Egyptian)'),
        ('الحساب لو سمحت', 'The bill please (Egyptian)'),
        ('ده بكام؟', 'How much is this? (Egyptian)'),
        ('ده لذيذ أوي', 'This is very delicious (Egyptian)'),
        ('عايز أطلب أكل', 'I want to order food (Egyptian)'),
        
        # Shopping - التسوق
        ('أريد أن أشتري هذا', 'I want to buy this'),
        ('كم سعر هذا؟', 'What is the price of this?'),
        ('هذا غالي جداً', 'This is very expensive'),
        ('هل يوجد خصم؟', 'Is there a discount?'),
        ('أين يمكنني أن أجد...؟', 'Where can I find...?'),
        ('هل تقبلون البطاقة الائتمانية؟', 'Do you accept credit cards?'),
        ('أريد إرجاع هذا', 'I want to return this'),
        ('هل يمكنني تجربة هذا؟', 'Can I try this on?'),
        
        # Egyptian Shopping - التسوق باللهجة المصرية
        ('عايز أشتري ده', 'I want to buy this (Egyptian)'),
        ('ده بكام؟', 'How much is this? (Egyptian)'),
        ('ده غالي أوي', 'This is very expensive (Egyptian)'),
        ('فيه تخفيض؟', 'Is there a discount? (Egyptian)'),
        ('فين ألاقي...؟', 'Where can I find...? (Egyptian)'),
        ('بتاخدوا فيزا؟', 'Do you take Visa? (Egyptian)'),
        ('عايز أرجع ده', 'I want to return this (Egyptian)'),
        ('ممكن أجرب ده؟', 'Can I try this? (Egyptian)'),
        
        # Transportation - المواصلات
        ('أين محطة الحافلات؟', 'Where is the bus station?'),
        ('كم تكلفة التذكرة؟', 'How much is the ticket?'),
        ('أريد تذكرة إلى القاهرة', 'I want a ticket to Cairo'),
        ('متى يصل القطار؟', 'When does the train arrive?'),
        ('هل هذا المقعد فارغ؟', 'Is this seat empty?'),
        ('أين المطار؟', 'Where is the airport?'),
        ('أريد تاكسي', 'I want a taxi'),
        
        # Egyptian Transportation - المواصلات باللهجة المصرية
        ('فين موقف الأتوبيس؟', 'Where is the bus stop? (Egyptian)'),
        ('التذكرة بكام؟', 'How much is the ticket? (Egyptian)'),
        ('عايز تذكرة للقاهرة', 'I want a ticket to Cairo (Egyptian)'),
        ('القطر هيوصل إمتى؟', 'When will the train arrive? (Egyptian)'),
        ('الكرسي ده فاضي؟', 'Is this seat empty? (Egyptian)'),
        ('فين المطار؟', 'Where is the airport? (Egyptian)'),
        ('عايز تاكسي', 'I want a taxi (Egyptian)'),
        
        # Time and Weather - الوقت والطقس
        ('كم الساعة؟', 'What time is it?'),
        ('الساعة الثالثة', 'It is three o\'clock'),
        ('الطقس جميل اليوم', 'The weather is beautiful today'),
        ('الجو بارد', 'It is cold'),
        ('الجو حار', 'It is hot'),
        ('هل ستمطر اليوم؟', 'Will it rain today?'),
        ('أمس كان الطقس سيئاً', 'Yesterday the weather was bad'),
        
        # Egyptian Time and Weather - الوقت والطقس باللهجة المصرية
        ('الساعة كام؟', 'What time is it? (Egyptian)'),
        ('الساعة تلاتة', 'It is three o\'clock (Egyptian)'),
        ('الجو حلو النهاردة', 'The weather is nice today (Egyptian)'),
        ('الجو برد', 'It is cold (Egyptian)'),
        ('الجو حر', 'It is hot (Egyptian)'),
        ('هتمطر النهاردة؟', 'Will it rain today? (Egyptian)'),
        ('إمبارح الجو كان وحش', 'Yesterday the weather was bad (Egyptian)'),
        
        # Common Expressions - التعبيرات الشائعة
        ('شكراً لك', 'Thank you'),
        ('عفواً', 'You are welcome'),
        ('آسف', 'Sorry'),
        ('لا مشكلة', 'No problem'),
        ('مع السلامة', 'Goodbye'),
        ('أراك لاحقاً', 'See you later'),
        ('حظاً سعيداً', 'Good luck'),
        ('مبروك', 'Congratulations'),
        ('عيد مبارك', 'Happy holiday'),
        ('كل عام وأنت بخير', 'Happy New Year'),
        
        # Egyptian Common Expressions - التعبيرات الشائعة باللهجة المصرية
        ('شكراً', 'Thank you (Egyptian)'),
        ('العفو', 'You are welcome (Egyptian)'),
        ('آسف', 'Sorry (Egyptian)'),
        ('مفيش مشكلة', 'No problem (Egyptian)'),
        ('سلام', 'Goodbye (Egyptian)'),
        ('أشوفك بعدين', 'See you later (Egyptian)'),
        ('ربنا يوفقك', 'Good luck (Egyptian)'),
        ('مبروك', 'Congratulations (Egyptian)'),
        ('كل سنة وإنت طيب', 'Happy New Year (Egyptian)'),
        ('الله يخليك', 'Please (Egyptian)'),
        ('يلا بقى', 'Come on (Egyptian)'),
        ('خلاص كده', 'That\'s it (Egyptian)'),
        ('معلش', 'Never mind (Egyptian)'),
        ('إن شاء الله', 'God willing (Egyptian)'),
        
        # Emotions and Feelings - المشاعر والأحاسيس
        ('أنا سعيد', 'I am happy'),
        ('أنا حزين', 'I am sad'),
        ('أنا متعب', 'I am tired'),
        ('أنا مريض', 'I am sick'),
        ('أنا بخير', 'I am fine'),
        ('أنا قلق', 'I am worried'),
        ('أنا متحمس', 'I am excited'),
        ('أنا غاضب', 'I am angry'),
        
        # Egyptian Emotions - المشاعر باللهجة المصرية
        ('أنا فرحان', 'I am happy (Egyptian)'),
        ('أنا زعلان', 'I am sad (Egyptian)'),
        ('أنا تعبان', 'I am tired (Egyptian)'),
        ('أنا عيان', 'I am sick (Egyptian)'),
        ('أنا كويس', 'I am fine (Egyptian)'),
        ('أنا قلقان', 'I am worried (Egyptian)'),
        ('أنا مبسوط', 'I am happy/excited (Egyptian)'),
        ('أنا زعلان', 'I am upset (Egyptian)'),
        
        # Work and Study - العمل والدراسة
        ('أين تعمل؟', 'Where do you work?'),
        ('أعمل في شركة تقنية', 'I work at a technology company'),
        ('ما هو تخصصك؟', 'What is your major?'),
        ('أدرس الطب', 'I study medicine'),
        ('أدرس الهندسة', 'I study engineering'),
        ('متى تبدأ العمل؟', 'When do you start work?'),
        ('أبدأ العمل في الثامنة', 'I start work at eight'),
        ('هل تحب عملك؟', 'Do you like your job?'),
        
        # Egyptian Work and Study - العمل والدراسة باللهجة المصرية
        ('إنت بتشتغل فين؟', 'Where do you work? (Egyptian)'),
        ('بشتغل في شركة', 'I work at a company (Egyptian)'),
        ('إنت بتدرس إيه؟', 'What do you study? (Egyptian)'),
        ('بدرس طب', 'I study medicine (Egyptian)'),
        ('بدرس هندسة', 'I study engineering (Egyptian)'),
        ('بتبدأ الشغل إمتى؟', 'When do you start work? (Egyptian)'),
        ('ببدأ الشغل الساعة تمانية', 'I start work at eight (Egyptian)'),
        ('بتحب شغلك؟', 'Do you like your job? (Egyptian)'),
        
        # Technology - التكنولوجيا
        ('هل لديك هاتف محمول؟', 'Do you have a mobile phone?'),
        ('أين الواي فاي؟', 'Where is the WiFi?'),
        ('ما كلمة المرور؟', 'What is the password?'),
        ('هل يمكنني استخدام الكمبيوتر؟', 'Can I use the computer?'),
        ('الإنترنت لا يعمل', 'The internet is not working'),
        
        # Egyptian Technology - التكنولوجيا باللهجة المصرية
        ('عندك موبايل؟', 'Do you have a mobile? (Egyptian)'),
        ('فين الواي فاي؟', 'Where is the WiFi? (Egyptian)'),
        ('إيه الباسورد؟', 'What is the password? (Egyptian)'),
        ('ممكن أستعمل الكمبيوتر؟', 'Can I use the computer? (Egyptian)'),
        ('النت مش شغال', 'The internet is not working (Egyptian)'),
        
        # Health - الصحة
        ('أنا لا أشعر بخير', 'I don\'t feel well'),
        ('أين المستشفى؟', 'Where is the hospital?'),
        ('أحتاج طبيب', 'I need a doctor'),
        ('رأسي يؤلمني', 'My head hurts'),
        ('معدتي تؤلمني', 'My stomach hurts'),
        ('أنا أتناول دواء', 'I am taking medicine'),
        
        # Egyptian Health - الصحة باللهجة المصرية
        ('مش حاسس بخير', 'I don\'t feel well (Egyptian)'),
        ('فين المستشفى؟', 'Where is the hospital? (Egyptian)'),
        ('محتاج دكتور', 'I need a doctor (Egyptian)'),
        ('راسي بتوجعني', 'My head hurts (Egyptian)'),
        ('بطني بتوجعني', 'My stomach hurts (Egyptian)'),
        ('باخد دوا', 'I am taking medicine (Egyptian)'),
        
        # Directions - الاتجاهات
        ('أين هذا المكان؟', 'Where is this place?'),
        ('اذهب يميناً', 'Go right'),
        ('اذهب يساراً', 'Go left'),
        ('اذهب مستقيماً', 'Go straight'),
        ('هل هذا قريب؟', 'Is this close?'),
        ('هل هذا بعيد؟', 'Is this far?'),
        
        # Egyptian Directions - الاتجاهات باللهجة المصرية
        ('فين المكان ده؟', 'Where is this place? (Egyptian)'),
        ('روح يمين', 'Go right (Egyptian)'),
        ('روح شمال', 'Go left (Egyptian)'),
        ('روح على طول', 'Go straight (Egyptian)'),
        ('ده قريب؟', 'Is this close? (Egyptian)'),
        ('ده بعيد؟', 'Is this far? (Egyptian)'),
        
        # LEVANTINE DIALECT - اللهجة الشامية (Syrian, Lebanese, Palestinian, Jordanian)
        
        # Levantine Greetings - التحيات الشامية
        ('مرحبا كيفك؟', 'Hello, how are you? (Levantine)'),
        ('أهلين', 'Hello (Levantine)'),
        ('كيف الصحة؟', 'How is your health? (Levantine)'),
        ('شو أخبارك؟', 'What\'s your news? (Levantine)'),
        ('الحمدلله منيح', 'Thank God, I\'m fine (Levantine)'),
        ('تسلم', 'Thank you (Levantine)'),
        ('يعطيك العافية', 'May God give you strength (Levantine)'),
        ('الله يعافيك', 'May God keep you healthy (Levantine)'),
        ('مع السلامة', 'Goodbye (Levantine)'),
        ('بشوفك بكرا', 'See you tomorrow (Levantine)'),
        
        # Levantine Daily Life - الحياة اليومية الشامية
        ('شو بدك؟', 'What do you want? (Levantine)'),
        ('وين رايح؟', 'Where are you going? (Levantine)'),
        ('بدي أكل', 'I want food (Levantine)'),
        ('جوعان كتير', 'Very hungry (Levantine)'),
        ('وين المطعم؟', 'Where is the restaurant? (Levantine)'),
        ('قديش هالشي؟', 'How much is this? (Levantine)'),
        ('غالي كتير', 'Very expensive (Levantine)'),
        ('رخيص', 'Cheap (Levantine)'),
        ('بدي أشتري', 'I want to buy (Levantine)'),
        ('مش عاجبني', 'I don\'t like it (Levantine)'),
        
        # Levantine Family - العائلة الشامية
        ('بابا', 'Dad (Levantine)'),
        ('ماما', 'Mom (Levantine)'),
        ('أخوي', 'My brother (Levantine)'),
        ('أختي', 'My sister (Levantine)'),
        ('جوزي', 'My husband (Levantine)'),
        ('مرتي', 'My wife (Levantine)'),
        ('ولدي', 'My son (Levantine)'),
        ('بنتي', 'My daughter (Levantine)'),
        ('جدي', 'My grandfather (Levantine)'),
        ('تيتة', 'My grandmother (Levantine)'),
        
        # Levantine Emotions - المشاعر الشامية
        ('مبسوط كتير', 'Very happy (Levantine)'),
        ('زعلان', 'Sad (Levantine)'),
        ('تعبان', 'Tired (Levantine)'),
        ('مريض', 'Sick (Levantine)'),
        ('منيح', 'Fine (Levantine)'),
        ('قلقان', 'Worried (Levantine)'),
        ('فرحان', 'Happy (Levantine)'),
        ('زهقان', 'Bored (Levantine)'),
        
        # GULF DIALECT - اللهجة الخليجية (Saudi, UAE, Kuwait, Qatar)
        
        # Gulf Greetings - التحيات الخليجية
        ('هلا والله', 'Hello (Gulf)'),
        ('شلونك؟', 'How are you? (Gulf)'),
        ('كيف الصحة والعافية؟', 'How is your health? (Gulf)'),
        ('الله يعطيك العافية', 'May God give you strength (Gulf)'),
        ('تسلم', 'Thank you (Gulf)'),
        ('ما عليك زود', 'You\'re welcome (Gulf)'),
        ('الله يسلمك', 'May God keep you safe (Gulf)'),
        ('مع السلامة', 'Goodbye (Gulf)'),
        ('إن شاء الله نشوفك قريب', 'God willing, we\'ll see you soon (Gulf)'),
        
        # Gulf Daily Life - الحياة اليومية الخليجية
        ('شنو تبي؟', 'What do you want? (Gulf)'),
        ('وين رايح؟', 'Where are you going? (Gulf)'),
        ('أبي آكل', 'I want to eat (Gulf)'),
        ('جوعان واجد', 'Very hungry (Gulf)'),
        ('وين المطعم؟', 'Where is the restaurant? (Gulf)'),
        ('بكم هذا؟', 'How much is this? (Gulf)'),
        ('غالي واجد', 'Very expensive (Gulf)'),
        ('رخيص', 'Cheap (Gulf)'),
        ('أبي أشتري', 'I want to buy (Gulf)'),
        ('ما يعجبني', 'I don\'t like it (Gulf)'),
        
        # Gulf Family - العائلة الخليجية
        ('والدي', 'My father (Gulf)'),
        ('والدتي', 'My mother (Gulf)'),
        ('أخوي', 'My brother (Gulf)'),
        ('أختي', 'My sister (Gulf)'),
        ('زوجي', 'My husband (Gulf)'),
        ('زوجتي', 'My wife (Gulf)'),
        ('ولدي', 'My son (Gulf)'),
        ('بنتي', 'My daughter (Gulf)'),
        ('جدي', 'My grandfather (Gulf)'),
        ('جدتي', 'My grandmother (Gulf)'),
        
        # Gulf Work - العمل الخليجي
        ('وين تشتغل؟', 'Where do you work? (Gulf)'),
        ('أشتغل في شركة', 'I work at a company (Gulf)'),
        ('شنو تدرس؟', 'What do you study? (Gulf)'),
        ('أدرس طب', 'I study medicine (Gulf)'),
        ('متى تبدأ الشغل؟', 'When do you start work? (Gulf)'),
        ('أبدأ الساعة ثمانية', 'I start at eight (Gulf)'),
        
        # MAGHREBI DIALECT - اللهجة المغاربية (Moroccan, Algerian, Tunisian)
        
        # Maghrebi Greetings - التحيات المغاربية
        ('أهلا وسهلا', 'Welcome (Maghrebi)'),
        ('كيف راك؟', 'How are you? (Maghrebi)'),
        ('لاباس عليك؟', 'Are you okay? (Maghrebi)'),
        ('الحمد لله بخير', 'Thank God, I\'m fine (Maghrebi)'),
        ('بركة الله فيك', 'God bless you (Maghrebi)'),
        ('الله يعطيك الصحة', 'May God give you health (Maghrebi)'),
        ('بسلامة', 'Goodbye (Maghrebi)'),
        ('نشوفك غدوة', 'See you tomorrow (Maghrebi)'),
        
        # Maghrebi Daily Life - الحياة اليومية المغاربية
        ('شنو بغيت؟', 'What do you want? (Maghrebi)'),
        ('فين غادي؟', 'Where are you going? (Maghrebi)'),
        ('بغيت ناكل', 'I want to eat (Maghrebi)'),
        ('جوعان بزاف', 'Very hungry (Maghrebi)'),
        ('فين المطعم؟', 'Where is the restaurant? (Maghrebi)'),
        ('بشحال هادا؟', 'How much is this? (Maghrebi)'),
        ('غالي بزاف', 'Very expensive (Maghrebi)'),
        ('رخيص', 'Cheap (Maghrebi)'),
        ('بغيت نشري', 'I want to buy (Maghrebi)'),
        ('ما عجبنيش', 'I don\'t like it (Maghrebi)'),
        
        # MORE EGYPTIAN VARIATIONS - المزيد من اللهجة المصرية
        
        # Egyptian Slang - العامية المصرية
        ('إيه ده؟', 'What is this? (Egyptian)'),
        ('مالك؟', 'What\'s wrong with you? (Egyptian)'),
        ('خلاص بقى', 'Enough already (Egyptian)'),
        ('يا عم', 'Hey man (Egyptian)'),
        ('يا أستاذ', 'Hey sir (Egyptian)'),
        ('حبيبي', 'My dear (Egyptian)'),
        ('يا حبيبتي', 'My dear (female) (Egyptian)'),
        ('ماشي', 'Okay (Egyptian)'),
        ('تمام', 'Perfect (Egyptian)'),
        ('عادي', 'Normal/Okay (Egyptian)'),
        ('مش مشكلة', 'No problem (Egyptian)'),
        ('ربنا يستر', 'May God protect us (Egyptian)'),
        ('إن شاء الله', 'God willing (Egyptian)'),
        ('الله أعلم', 'God knows (Egyptian)'),
        
        # Egyptian Food Culture - ثقافة الطعام المصرية
        ('عايز فول وطعمية', 'I want foul and falafel (Egyptian)'),
        ('فين عربية الفول؟', 'Where is the foul cart? (Egyptian)'),
        ('عايز كشري', 'I want koshari (Egyptian)'),
        ('الملوخية حلوة', 'The molokhia is delicious (Egyptian)'),
        ('عايز شاي بالنعناع', 'I want mint tea (Egyptian)'),
        ('القهوة سادة', 'Plain coffee (Egyptian)'),
        ('عايز عصير قصب', 'I want sugarcane juice (Egyptian)'),
        ('الرقاق لذيذ', 'The raqaq is delicious (Egyptian)'),
        
        # BUSINESS AND PROFESSIONAL - الأعمال والمهن
        
        # Business Arabic - العربية التجارية
        ('أريد عقد اجتماع', 'I want to schedule a meeting'),
        ('متى موعد الاجتماع؟', 'When is the meeting?'),
        ('أين مكتبك؟', 'Where is your office?'),
        ('هل يمكننا مناقشة العقد؟', 'Can we discuss the contract?'),
        ('ما هو السعر النهائي؟', 'What is the final price?'),
        ('أحتاج إلى فاتورة', 'I need an invoice'),
        ('متى التسليم؟', 'When is the delivery?'),
        ('هذا العرض مقبول', 'This offer is acceptable'),
        ('نحتاج إلى مزيد من الوقت', 'We need more time'),
        ('شكراً للتعاون', 'Thank you for cooperation'),
        
        # Professional Titles - الألقاب المهنية
        ('أنا مدير', 'I am a manager'),
        ('أنا محاسب', 'I am an accountant'),
        ('أنا محامي', 'I am a lawyer'),
        ('أنا صيدلي', 'I am a pharmacist'),
        ('أنا ممرض', 'I am a nurse'),
        ('أنا مدرس', 'I am a teacher'),
        ('أنا مبرمج', 'I am a programmer'),
        ('أنا مهندس معماري', 'I am an architect'),
        ('أنا طبيب أسنان', 'I am a dentist'),
        ('أنا طيار', 'I am a pilot'),
        
        # MEDICAL TERMS - المصطلحات الطبية
        
        # Medical Conditions - الحالات الطبية
        ('أشعر بألم في صدري', 'I feel pain in my chest'),
        ('لدي صداع شديد', 'I have a severe headache'),
        ('أعاني من الحمى', 'I suffer from fever'),
        ('أحتاج إلى دواء', 'I need medicine'),
        ('متى موعد العملية؟', 'When is the surgery?'),
        ('أين قسم الطوارئ؟', 'Where is the emergency department?'),
        ('أحتاج إلى أشعة سينية', 'I need an X-ray'),
        ('هل أحتاج إلى تحاليل؟', 'Do I need tests?'),
        ('متى النتائج؟', 'When are the results?'),
        ('أشعر بتحسن', 'I feel better'),
        
        # TECHNOLOGY TERMS - المصطلحات التقنية
        
        # Technology and Internet - التكنولوجيا والإنترنت
        ('أحتاج إلى كمبيوتر جديد', 'I need a new computer'),
        ('البرنامج لا يعمل', 'The program doesn\'t work'),
        ('أين كلمة المرور؟', 'Where is the password?'),
        ('الإنترنت بطيء', 'The internet is slow'),
        ('أحتاج إلى تحديث النظام', 'I need to update the system'),
        ('هل يمكنك إصلاح هذا؟', 'Can you fix this?'),
        ('أريد تنزيل التطبيق', 'I want to download the app'),
        ('البطارية فارغة', 'The battery is dead'),
        ('أحتاج إلى شاحن', 'I need a charger'),
        ('الشاشة مكسورة', 'The screen is broken'),
        
        # TRAVEL AND TOURISM - السفر والسياحة
        
        # Travel Phrases - عبارات السفر
        ('أين مكتب السياحة؟', 'Where is the tourism office?'),
        ('أريد حجز فندق', 'I want to book a hotel'),
        ('كم تكلفة الغرفة؟', 'How much does the room cost?'),
        ('أين الشاطئ؟', 'Where is the beach?'),
        ('متى يفتح المتحف؟', 'When does the museum open?'),
        ('أريد خريطة المدينة', 'I want a city map'),
        ('هل هناك جولات سياحية؟', 'Are there tourist tours?'),
        ('أين أقرب صراف آلي؟', 'Where is the nearest ATM?'),
        ('أحتاج إلى تاكسي للمطار', 'I need a taxi to the airport'),
        ('متى الرحلة التالية؟', 'When is the next flight?'),
        
        # Hotel and Accommodation - الفندق والإقامة
        ('أريد غرفة لليلة واحدة', 'I want a room for one night'),
        ('هل الإفطار مشمول؟', 'Is breakfast included?'),
        ('أين المصعد؟', 'Where is the elevator?'),
        ('المكيف لا يعمل', 'The air conditioning doesn\'t work'),
        ('أحتاج إلى منشفة إضافية', 'I need an extra towel'),
        ('متى وقت تسجيل الخروج؟', 'What time is checkout?'),
        ('هل يمكنني ترك الحقائب؟', 'Can I leave my bags?'),
        ('أين حمام السباحة؟', 'Where is the swimming pool?'),
        
        # EDUCATION - التعليم
        
        # School and University - المدرسة والجامعة
        ('متى تبدأ الدراسة؟', 'When does school start?'),
        ('أين القاعة رقم 101؟', 'Where is room 101?'),
        ('متى الامتحان؟', 'When is the exam?'),
        ('أحتاج إلى كتاب', 'I need a book'),
        ('أين المكتبة؟', 'Where is the library?'),
        ('هل يمكنني استعارة هذا الكتاب؟', 'Can I borrow this book?'),
        ('متى موعد تسليم البحث؟', 'When is the research due?'),
        ('أحتاج مساعدة في الرياضيات', 'I need help with mathematics'),
        ('أين مكتب الأستاذ؟', 'Where is the professor\'s office?'),
        ('هل هناك دروس إضافية؟', 'Are there extra classes?'),
        
        # SPORTS AND ENTERTAINMENT - الرياضة والترفيه
        
        # Sports - الرياضة
        ('أحب كرة القدم', 'I love football'),
        ('متى المباراة؟', 'When is the match?'),
        ('من الفريق المفضل لديك؟', 'What is your favorite team?'),
        ('أريد تذكرة للمباراة', 'I want a ticket for the match'),
        ('أين الملعب؟', 'Where is the stadium?'),
        ('هل تلعب كرة السلة؟', 'Do you play basketball?'),
        ('أريد الانضمام للنادي', 'I want to join the club'),
        ('متى التمرين؟', 'When is practice?'),
        
        # Entertainment - الترفيه
        ('أين السينما؟', 'Where is the cinema?'),
        ('متى يبدأ الفيلم؟', 'When does the movie start?'),
        ('كم سعر التذكرة؟', 'How much is the ticket?'),
        ('أريد مشاهدة فيلم كوميدي', 'I want to watch a comedy movie'),
        ('هل هناك حفلة موسيقية؟', 'Is there a concert?'),
        ('أين المسرح؟', 'Where is the theater?'),
        ('أحب الموسيقى الكلاسيكية', 'I love classical music'),
        ('هل تعزف على آلة موسيقية؟', 'Do you play a musical instrument?'),
        
        # WEATHER EXPRESSIONS - تعبيرات الطقس
        
        # Weather Conditions - أحوال الطقس
        ('الطقس ممطر اليوم', 'It\'s rainy today'),
        ('الجو مشمس', 'It\'s sunny'),
        ('هناك رياح قوية', 'There are strong winds'),
        ('الجو غائم', 'It\'s cloudy'),
        ('درجة الحرارة عالية', 'The temperature is high'),
        ('الجو معتدل', 'The weather is moderate'),
        ('هناك عاصفة', 'There is a storm'),
        ('الجو رطب', 'It\'s humid'),
        ('الطقس جاف', 'The weather is dry'),
        ('متى ستتحسن الأحوال الجوية؟', 'When will the weather improve?'),
        
        # SHOPPING CATEGORIES - فئات التسوق
        
        # Clothing - الملابس
        ('أريد قميصاً أزرق', 'I want a blue shirt'),
        ('هل يوجد مقاس أكبر؟', 'Is there a larger size?'),
        ('أين غرفة القياس؟', 'Where is the fitting room?'),
        ('هذا ضيق جداً', 'This is too tight'),
        ('أحتاج إلى حذاء', 'I need shoes'),
        ('ما هو آخر موضة؟', 'What is the latest fashion?'),
        ('هل يوجد تخفيضات؟', 'Are there discounts?'),
        ('أريد إرجاع هذا', 'I want to return this'),
        
        # Electronics - الإلكترونيات
        ('أحتاج إلى هاتف جديد', 'I need a new phone'),
        ('هل هناك ضمان؟', 'Is there a warranty?'),
        ('كم تدوم البطارية؟', 'How long does the battery last?'),
        ('أريد سماعات', 'I want headphones'),
        ('هل يدعم الواي فاي؟', 'Does it support WiFi?'),
        ('أين قسم الكمبيوترات؟', 'Where is the computer section?'),
        ('أحتاج إلى كابل شحن', 'I need a charging cable'),
        ('هل يمكن إصلاح هذا؟', 'Can this be repaired?'),
        
        # FOOD VARIETIES - أنواع الطعام
        
        # International Cuisine - المطبخ العالمي
        ('أحب الطعام الإيطالي', 'I love Italian food'),
        ('أين مطعم صيني؟', 'Where is a Chinese restaurant?'),
        ('أريد بيتزا', 'I want pizza'),
        ('هل يوجد طعام حلال؟', 'Is there halal food?'),
        ('أنا نباتي', 'I am vegetarian'),
        ('لدي حساسية من المكسرات', 'I am allergic to nuts'),
        ('أريد طعاماً حاراً', 'I want spicy food'),
        ('هل يمكن تقليل الملح؟', 'Can you reduce the salt?'),
        ('الطعام بارد', 'The food is cold'),
        ('أريد الحساب', 'I want the bill'),
        
        # COMMON EXPRESSIONS IN ALL DIALECTS
        
        # Universal Arabic Expressions - التعبيرات العربية العامة
        ('بسم الله', 'In the name of God'),
        ('الحمد لله', 'Praise be to God'),
        ('إن شاء الله', 'God willing'),
        ('ما شاء الله', 'What God willed'),
        ('بارك الله فيك', 'May God bless you'),
        ('جزاك الله خيراً', 'May God reward you'),
        ('أستغفر الله', 'I seek God\'s forgiveness'),
        ('لا حول ولا قوة إلا بالله', 'There is no power except with God'),
        ('سبحان الله', 'Glory be to God'),
        ('الله أكبر', 'God is great'),
        
        # Time Expressions - تعبيرات الوقت
        ('في الصباح الباكر', 'Early in the morning'),
        ('بعد الظهر', 'In the afternoon'),
        ('في المساء', 'In the evening'),
        ('في منتصف الليل', 'At midnight'),
        ('الأسبوع القادم', 'Next week'),
        ('الشهر الماضي', 'Last month'),
        ('السنة القادمة', 'Next year'),
        ('منذ زمن طويل', 'A long time ago'),
        ('في المستقبل القريب', 'In the near future'),
        ('في الوقت المناسب', 'At the right time')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO translations (arabic_text, english_text)
        VALUES (?, ?)
    ''', sample_translations)
    
    conn.commit()
    conn.close()

def detect_language(text):
    """Detect if text is Arabic or English"""
    arabic_chars = re.findall(r'[\u0600-\u06FF]', text)
    english_chars = re.findall(r'[a-zA-Z]', text)
    
    if len(arabic_chars) > len(english_chars):
        return 'arabic'
    else:
        return 'english'

def translate_text(text):
    """Translate text between Arabic and English"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Clean and normalize text
    text = text.strip()
    source_lang = detect_language(text)
    
    if source_lang == 'arabic':
        # Search for Arabic to English translation
        cursor.execute('''
            SELECT english_text FROM translations 
            WHERE arabic_text LIKE ? OR arabic_text = ?
            ORDER BY 
                CASE WHEN arabic_text = ? THEN 1 ELSE 2 END,
                LENGTH(arabic_text)
            LIMIT 1
        ''', (f'%{text}%', text, text))
        
        result = cursor.fetchone()
        if result:
            translation = result[0]
            target_lang = 'english'
        else:
            # Try word-by-word translation for longer texts
            words = text.split()
            translated_words = []
            for word in words:
                cursor.execute('''
                    SELECT english_text FROM translations 
                    WHERE arabic_text LIKE ?
                    LIMIT 1
                ''', (f'%{word}%',))
                word_result = cursor.fetchone()
                if word_result:
                    translated_words.append(word_result[0])
                else:
                    translated_words.append(f"[{word}]")  # Keep untranslated words in brackets
            
            if translated_words:
                translation = ' '.join(translated_words)
                target_lang = 'english'
            else:
                translation = "Translation not found. Try adding this phrase to improve the translator."
                target_lang = 'english'
    
    else:  # English text
        # Search for English to Arabic translation
        cursor.execute('''
            SELECT arabic_text FROM translations 
            WHERE english_text LIKE ? OR english_text = ?
            ORDER BY 
                CASE WHEN english_text = ? THEN 1 ELSE 2 END,
                LENGTH(english_text)
            LIMIT 1
        ''', (f'%{text}%', text, text))
        
        result = cursor.fetchone()
        if result:
            translation = result[0]
            target_lang = 'arabic'
        else:
            # Try word-by-word translation
            words = text.split()
            translated_words = []
            for word in words:
                cursor.execute('''
                    SELECT arabic_text FROM translations 
                    WHERE english_text LIKE ?
                    LIMIT 1
                ''', (f'%{word}%',))
                word_result = cursor.fetchone()
                if word_result:
                    translated_words.append(word_result[0])
                else:
                    translated_words.append(f"[{word}]")
            
            if translated_words:
                translation = ' '.join(translated_words)
                target_lang = 'arabic'
            else:
                translation = "الترجمة غير موجودة. جرب إضافة هذه العبارة لتحسين المترجم."
                target_lang = 'arabic'
    
    # Log translation
    cursor.execute('''
        INSERT INTO translation_history (source_text, translated_text, source_lang, target_lang)
        VALUES (?, ?, ?, ?)
    ''', (text, translation, source_lang, target_lang))
    
    conn.commit()
    conn.close()
    
    return {
        'source_text': text,
        'translated_text': translation,
        'source_lang': source_lang,
        'target_lang': target_lang
    }

@app.route('/')
def index():
    """Main translator page"""
    return render_template('translator.html')

@app.route('/translate', methods=['POST'])
def translate():
    """Handle translation requests"""
    data = request.get_json()
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({'error': 'Text is required for translation'}), 400
    
    try:
        result = translate_text(text)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': f'Translation error: {str(e)}'}), 500

@app.route('/add_translation', methods=['POST'])
def add_translation():
    """Add new translation pair"""
    data = request.get_json()
    
    arabic_text = data.get('arabic_text', '').strip()
    english_text = data.get('english_text', '').strip()
    
    if not arabic_text or not english_text:
        return jsonify({'error': 'Both Arabic and English texts are required'}), 400
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO translations (arabic_text, english_text)
        VALUES (?, ?)
    ''', (arabic_text, english_text))
    
    conn.commit()
    translation_id = cursor.lastrowid
    conn.close()
    
    return jsonify({'success': True, 'translation_id': translation_id})

@app.route('/history')
def get_history():
    """Get translation history"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT source_text, translated_text, source_lang, target_lang, timestamp 
        FROM translation_history 
        ORDER BY timestamp DESC 
        LIMIT 50
    ''')
    
    history = []
    for row in cursor.fetchall():
        history.append({
            'source_text': row[0],
            'translated_text': row[1],
            'source_lang': row[2],
            'target_lang': row[3],
            'timestamp': row[4]
        })
    
    conn.close()
    return jsonify({'history': history})

@app.route('/random_phrase')
def random_phrase():
    """Get a random phrase for learning"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute('SELECT arabic_text, english_text FROM translations ORDER BY RANDOM() LIMIT 1')
    result = cursor.fetchone()
    
    conn.close()
    
    if result:
        return jsonify({
            'arabic_text': result[0],
            'english_text': result[1]
        })
    
    return jsonify({'error': 'No phrases found'}), 404

if __name__ == '__main__':
    # Initialize database
    init_db()
    print("Translator database initialized!")
    print("Starting Arabic-English Translator Application...")
    app.run(debug=True, host='0.0.0.0', port=5000)

# القاموس العربي الإنجليزي - Arabic English Dictionary

A comprehensive web-based Arabic-English dictionary application with modern UI, RTL support, and advanced search capabilities.

## Features / المميزات

### Core Features / المميزات الأساسية
- **Bidirectional Search** / البحث ثنائي الاتجاه
  - Search Arabic words and get English translations
  - Search English words and get Arabic translations
  - Search in definitions and examples

- **Rich Word Information** / معلومات شاملة عن الكلمات
  - Arabic and English definitions
  - Pronunciation guides
  - Part of speech classification
  - Usage examples in both languages
  - Word categories and difficulty levels

- **Interactive Features** / المميزات التفاعلية
  - Add new words to the dictionary
  - Random word generator for learning
  - Category-based browsing
  - Real-time search suggestions

### Technical Features / المميزات التقنية
- **Modern UI/UX** / واجهة مستخدم حديثة
  - Responsive design for all devices
  - Arabic RTL support
  - Beautiful gradient backgrounds
  - Smooth animations and transitions

- **Advanced Search** / بحث متقدم
  - Full-text search in Arabic and English
  - Category filtering
  - Search history tracking
  - Auto-complete suggestions

## Installation / التثبيت

### Prerequisites / المتطلبات
- Python 3.7 or higher
- pip (Python package installer)

### Setup Steps / خطوات التثبيت

1. **Clone or download the project** / نسخ أو تحميل المشروع
   ```bash
   cd dictionary_app
   ```

2. **Create virtual environment** / إنشاء بيئة افتراضية
   ```bash
   python -m venv venv
   
   # On Windows / في ويندوز
   venv\Scripts\activate
   
   # On macOS/Linux / في ماك/لينكس
   source venv/bin/activate
   ```

3. **Install dependencies** / تثبيت المتطلبات
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application** / تشغيل التطبيق
   ```bash
   python app.py
   ```

5. **Open in browser** / فتح في المتصفح
   ```
   http://localhost:5000
   ```

## Usage / الاستخدام

### Basic Search / البحث الأساسي
1. Enter a word in Arabic or English in the search box
2. Select search type (Arabic, English, or Both)
3. Press Enter or click the search button
4. Browse through the results

### Adding New Words / إضافة كلمات جديدة
1. Click the "إضافة كلمة / Add Word" button
2. Fill in the required fields (Arabic and English words)
3. Optionally add pronunciation, definitions, examples, and categories
4. Click "إضافة / Add Word" to save

### Random Word Learning / تعلم كلمات عشوائية
- Click "كلمة عشوائية / Random Word" to discover new vocabulary
- Perfect for daily vocabulary building

### Keyboard Shortcuts / اختصارات لوحة المفاتيح
- `Ctrl + K`: Focus search input
- `Enter`: Perform search
- `Escape`: Close modal dialogs

## Project Structure / هيكل المشروع

```
dictionary_app/
├── app.py                 # Main Flask application
├── dictionary.db          # SQLite database (auto-created)
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── dictionary.html   # Main HTML template
└── static/
    ├── style.css         # CSS styles with RTL support
    └── script.js         # JavaScript functionality
```

## Database Schema / مخطط قاعدة البيانات

### Dictionary Table / جدول القاموس
- `id`: Primary key
- `arabic_word`: Arabic word (required)
- `english_word`: English translation (required)
- `pronunciation`: Phonetic pronunciation
- `part_of_speech`: Word type (noun, verb, etc.)
- `definition_ar`: Arabic definition
- `definition_en`: English definition
- `example_ar`: Arabic usage example
- `example_en`: English usage example
- `category`: Word category
- `difficulty_level`: Learning difficulty (1-3)
- `created_at`: Timestamp

### Search History Table / جدول تاريخ البحث
- `id`: Primary key
- `search_term`: Searched word
- `search_type`: Type of search performed
- `timestamp`: When the search was made

## API Endpoints / نقاط الاتصال

### GET Routes
- `/` - Main dictionary page
- `/categories` - Get all word categories
- `/random_word` - Get a random word for learning

### POST Routes
- `/search` - Search for words
  ```json
  {
    "term": "search term",
    "type": "arabic|english|both"
  }
  ```

- `/add_word` - Add new word to dictionary
  ```json
  {
    "arabic_word": "required",
    "english_word": "required",
    "pronunciation": "optional",
    "part_of_speech": "optional",
    "definition_ar": "optional",
    "definition_en": "optional",
    "example_ar": "optional",
    "example_en": "optional",
    "category": "optional",
    "difficulty_level": 1
  }
  ```

## Sample Data / بيانات تجريبية

The application comes pre-loaded with sample Arabic-English word pairs including:
- Basic vocabulary (كتاب/book, قلم/pen, بيت/house)
- Common words with full definitions and examples
- Different categories (education, nature, technology, etc.)

## Customization / التخصيص

### Adding More Sample Data / إضافة المزيد من البيانات
Edit the `sample_data` list in `app.py` to include more words.

### Styling / التنسيق
Modify `static/style.css` to customize the appearance:
- Colors and gradients
- Fonts and typography
- Layout and spacing
- RTL/LTR text direction

### Features / المميزات
Extend functionality by:
- Adding audio pronunciation
- Implementing user accounts
- Adding word favorites
- Creating learning games

## Browser Support / دعم المتصفحات

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Contributing / المساهمة

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License / الترخيص

This project is licensed under the MIT License.

## Support / الدعم

For questions or issues:
- Check the documentation above
- Review the code comments
- Test with sample data first

## Future Enhancements / التحسينات المستقبلية

- [ ] Audio pronunciation support
- [ ] User authentication and personal dictionaries
- [ ] Advanced search filters
- [ ] Export/import functionality
- [ ] Mobile app version
- [ ] Offline support with service workers
- [ ] Multi-language support beyond Arabic-English

---

**Happy Learning! / تعلم سعيد!** 📚✨

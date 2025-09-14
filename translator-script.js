// Arabic-English Translator Application JavaScript
class TranslatorApp {
    constructor() {
        this.sourceText = document.getElementById('sourceText');
        this.translateBtn = document.getElementById('translateBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.translationResult = document.getElementById('translationResult');
        this.sourceLanguage = document.getElementById('sourceLanguage');
        this.targetLanguage = document.getElementById('targetLanguage');
        this.loadingSpinner = document.getElementById('loadingSpinner');
        this.welcomeSection = document.getElementById('welcomeSection');
        this.copyBtn = document.getElementById('copyBtn');
        this.speakBtn = document.getElementById('speakBtn');
        this.outputActions = document.getElementById('outputActions');
        this.randomPhraseBtn = document.getElementById('randomPhraseBtn');
        this.historyBtn = document.getElementById('historyBtn');
        this.addTranslationBtn = document.getElementById('addTranslationBtn');
        this.historySection = document.getElementById('historySection');
        this.closeHistoryBtn = document.getElementById('closeHistoryBtn');
        this.historyList = document.getElementById('historyList');
        this.addTranslationModal = document.getElementById('addTranslationModal');
        this.addTranslationForm = document.getElementById('addTranslationForm');
        this.closeModal = document.getElementById('closeModal');
        this.cancelAdd = document.getElementById('cancelAdd');
        this.toast = document.getElementById('toast');
        
        this.currentTranslation = null;
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        // Translation functionality
        this.translateBtn.addEventListener('click', () => this.performTranslation());
        this.sourceText.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                this.performTranslation();
            }
        });

        // Real-time language detection
        this.sourceText.addEventListener('input', () => {
            this.detectAndUpdateLanguage();
            const text = this.sourceText.value.trim();
            if (text.length === 0) {
                this.showWelcomeSection();
                this.clearTranslation();
            }
        });

        // Clear functionality
        this.clearBtn.addEventListener('click', () => this.clearAll());

        // Copy and speak functionality
        this.copyBtn.addEventListener('click', () => this.copyTranslation());
        this.speakBtn.addEventListener('click', () => this.speakTranslation());

        // Quick actions
        this.randomPhraseBtn.addEventListener('click', () => this.getRandomPhrase());
        this.historyBtn.addEventListener('click', () => this.showHistory());
        this.addTranslationBtn.addEventListener('click', () => this.showAddTranslationModal());

        // History functionality
        this.closeHistoryBtn.addEventListener('click', () => this.hideHistory());

        // Modal functionality
        this.closeModal.addEventListener('click', () => this.hideAddTranslationModal());
        this.cancelAdd.addEventListener('click', () => this.hideAddTranslationModal());
        this.addTranslationForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.addNewTranslation();
        });

        // Sample phrase buttons
        document.querySelectorAll('.phrase-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const text = btn.getAttribute('data-text');
                this.sourceText.value = text;
                this.detectAndUpdateLanguage();
                this.performTranslation();
            });
        });

        // Close modal when clicking outside
        this.addTranslationModal.addEventListener('click', (e) => {
            if (e.target === this.addTranslationModal) {
                this.hideAddTranslationModal();
            }
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.hideAddTranslationModal();
                this.hideHistory();
            }
            if (e.ctrlKey && e.key === 'k') {
                e.preventDefault();
                this.sourceText.focus();
            }
        });
    }

    detectAndUpdateLanguage() {
        const text = this.sourceText.value.trim();
        if (!text) {
            this.sourceLanguage.textContent = 'اكتشاف تلقائي / Auto-detect';
            this.sourceLanguage.className = '';
            return;
        }

        const arabicChars = (text.match(/[\u0600-\u06FF]/g) || []).length;
        const englishChars = (text.match(/[a-zA-Z]/g) || []).length;

        if (arabicChars > englishChars) {
            this.sourceLanguage.textContent = 'عربي / Arabic';
            this.sourceLanguage.className = 'language-detected arabic';
            this.targetLanguage.textContent = 'إنجليزي / English';
        } else if (englishChars > 0) {
            this.sourceLanguage.textContent = 'English / إنجليزي';
            this.sourceLanguage.className = 'language-detected english';
            this.targetLanguage.textContent = 'عربي / Arabic';
        } else {
            this.sourceLanguage.textContent = 'اكتشاف تلقائي / Auto-detect';
            this.sourceLanguage.className = '';
        }
    }

    async performTranslation() {
        const text = this.sourceText.value.trim();
        if (!text) {
            this.showToast('يرجى إدخال نص للترجمة / Please enter text to translate', 'error');
            return;
        }

        this.showLoading();
        this.hideWelcomeSection();

        try {
            const response = await fetch('/translate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            });

            const data = await response.json();

            if (response.ok) {
                this.displayTranslation(data);
            } else {
                this.showToast(data.error || 'حدث خطأ في الترجمة / Translation error occurred', 'error');
            }
        } catch (error) {
            console.error('Translation error:', error);
            this.showToast('خطأ في الاتصال / Connection error', 'error');
        } finally {
            this.hideLoading();
        }
    }

    displayTranslation(data) {
        this.currentTranslation = data;
        
        // Update language indicators
        if (data.source_lang === 'arabic') {
            this.sourceLanguage.textContent = 'عربي / Arabic';
            this.sourceLanguage.className = 'language-detected arabic';
            this.targetLanguage.textContent = 'إنجليزي / English';
        } else {
            this.sourceLanguage.textContent = 'English / إنجليزي';
            this.sourceLanguage.className = 'language-detected english';
            this.targetLanguage.textContent = 'عربي / Arabic';
        }

        // Display translation
        this.translationResult.innerHTML = `
            <div class="translation-text" dir="${data.target_lang === 'arabic' ? 'rtl' : 'ltr'}">
                ${data.translated_text}
            </div>
        `;
        
        this.translationResult.classList.add('has-content');
        this.outputActions.style.display = 'flex';
    }

    clearTranslation() {
        this.translationResult.innerHTML = `
            <div class="placeholder-text">
                <i class="fas fa-language"></i>
                <p>الترجمة ستظهر هنا</p>
                <p>Translation will appear here</p>
            </div>
        `;
        this.translationResult.classList.remove('has-content');
        this.outputActions.style.display = 'none';
        this.targetLanguage.textContent = 'الترجمة / Translation';
        this.currentTranslation = null;
    }

    clearAll() {
        this.sourceText.value = '';
        this.clearTranslation();
        this.sourceLanguage.textContent = 'اكتشاف تلقائي / Auto-detect';
        this.sourceLanguage.className = '';
        this.showWelcomeSection();
    }

    async copyTranslation() {
        if (!this.currentTranslation) return;

        try {
            await navigator.clipboard.writeText(this.currentTranslation.translated_text);
            this.showToast('تم نسخ الترجمة / Translation copied');
        } catch (error) {
            console.error('Copy error:', error);
            this.showToast('فشل في النسخ / Copy failed', 'error');
        }
    }

    speakTranslation() {
        if (!this.currentTranslation) return;

        const utterance = new SpeechSynthesisUtterance(this.currentTranslation.translated_text);
        utterance.lang = this.currentTranslation.target_lang === 'arabic' ? 'ar-SA' : 'en-US';
        speechSynthesis.speak(utterance);
    }

    async getRandomPhrase() {
        this.showLoading();

        try {
            const response = await fetch('/random_phrase');
            const data = await response.json();

            if (response.ok) {
                // Randomly choose Arabic or English as source
                const useArabic = Math.random() > 0.5;
                const sourceText = useArabic ? data.arabic_text : data.english_text;
                
                this.sourceText.value = sourceText;
                this.detectAndUpdateLanguage();
                this.performTranslation();
            } else {
                this.showToast(data.error || 'خطأ في جلب العبارة / Error fetching phrase', 'error');
            }
        } catch (error) {
            console.error('Random phrase error:', error);
            this.showToast('خطأ في الاتصال / Connection error', 'error');
        } finally {
            this.hideLoading();
        }
    }

    async showHistory() {
        this.showLoading();

        try {
            const response = await fetch('/history');
            const data = await response.json();

            if (response.ok) {
                this.displayHistory(data.history);
                this.historySection.style.display = 'block';
            } else {
                this.showToast('خطأ في جلب السجل / Error fetching history', 'error');
            }
        } catch (error) {
            console.error('History error:', error);
            this.showToast('خطأ في الاتصال / Connection error', 'error');
        } finally {
            this.hideLoading();
        }
    }

    displayHistory(history) {
        if (history.length === 0) {
            this.historyList.innerHTML = `
                <div class="empty-history">
                    <i class="fas fa-history"></i>
                    <p>لا يوجد سجل ترجمات بعد</p>
                    <p>No translation history yet</p>
                </div>
            `;
            return;
        }

        this.historyList.innerHTML = '';
        history.forEach(item => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';
            historyItem.innerHTML = `
                <div class="history-source" dir="${item.source_lang === 'arabic' ? 'rtl' : 'ltr'}">
                    ${item.source_text}
                </div>
                <div class="history-translation" dir="${item.target_lang === 'arabic' ? 'rtl' : 'ltr'}">
                    ${item.translated_text}
                </div>
                <div class="history-meta">
                    <span>${item.source_lang === 'arabic' ? 'عربي → إنجليزي' : 'English → عربي'}</span>
                    <span>${new Date(item.timestamp).toLocaleString()}</span>
                </div>
            `;
            
            // Click to use translation
            historyItem.addEventListener('click', () => {
                this.sourceText.value = item.source_text;
                this.detectAndUpdateLanguage();
                this.displayTranslation({
                    source_text: item.source_text,
                    translated_text: item.translated_text,
                    source_lang: item.source_lang,
                    target_lang: item.target_lang
                });
                this.hideHistory();
            });
            
            this.historyList.appendChild(historyItem);
        });
    }

    hideHistory() {
        this.historySection.style.display = 'none';
    }

    showAddTranslationModal() {
        this.addTranslationModal.style.display = 'block';
        document.body.style.overflow = 'hidden';
    }

    hideAddTranslationModal() {
        this.addTranslationModal.style.display = 'none';
        document.body.style.overflow = 'auto';
        this.addTranslationForm.reset();
    }

    async addNewTranslation() {
        const arabicText = document.getElementById('arabicText').value.trim();
        const englishText = document.getElementById('englishText').value.trim();

        if (!arabicText || !englishText) {
            this.showToast('النص العربي والإنجليزي مطلوبان / Both Arabic and English texts are required', 'error');
            return;
        }

        try {
            const response = await fetch('/add_translation', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    arabic_text: arabicText,
                    english_text: englishText
                })
            });

            const data = await response.json();

            if (response.ok) {
                this.showToast('تم إضافة الترجمة بنجاح / Translation added successfully');
                this.hideAddTranslationModal();
            } else {
                this.showToast(data.error || 'خطأ في إضافة الترجمة / Error adding translation', 'error');
            }
        } catch (error) {
            console.error('Add translation error:', error);
            this.showToast('خطأ في الاتصال / Connection error', 'error');
        }
    }

    showLoading() {
        this.loadingSpinner.style.display = 'block';
    }

    hideLoading() {
        this.loadingSpinner.style.display = 'none';
    }

    showWelcomeSection() {
        this.welcomeSection.style.display = 'block';
    }

    hideWelcomeSection() {
        this.welcomeSection.style.display = 'none';
    }

    showToast(message, type = 'success') {
        this.toast.textContent = message;
        this.toast.className = `toast ${type}`;
        this.toast.classList.add('show');

        setTimeout(() => {
            this.toast.classList.remove('show');
        }, 3000);
    }
}

// Additional CSS for empty history
const additionalStyles = `
    .empty-history {
        text-align: center;
        padding: 60px 20px;
        color: #a0aec0;
    }
    
    .empty-history i {
        font-size: 3rem;
        margin-bottom: 20px;
    }
    
    .empty-history p {
        margin-bottom: 10px;
        font-size: 1.1rem;
    }
    
    .translation-text {
        font-size: 1.2rem;
        line-height: 1.6;
        color: #2d3748;
        padding: 10px 0;
    }
    
    .history-item {
        cursor: pointer;
    }
    
    .history-item:hover {
        background: #e2e8f0 !important;
    }
`;

// Add additional styles to the page
const styleSheet = document.createElement('style');
styleSheet.textContent = additionalStyles;
document.head.appendChild(styleSheet);

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.translator = new TranslatorApp();
    
    // Add keyboard shortcut info to the page
    console.log('Translator App Shortcuts:');
    console.log('Ctrl+K: Focus input');
    console.log('Ctrl+Enter: Translate');
    console.log('Escape: Close modals');
});

// Service Worker for offline functionality (optional)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}

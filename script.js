// Dictionary Application JavaScript
class DictionaryApp {
    constructor() {
        this.searchInput = document.getElementById('searchInput');
        this.searchBtn = document.getElementById('searchBtn');
        this.searchResults = document.getElementById('searchResults');
        this.loadingSpinner = document.getElementById('loadingSpinner');
        this.welcomeSection = document.getElementById('welcomeSection');
        this.addWordBtn = document.getElementById('addWordBtn');
        this.randomWordBtn = document.getElementById('randomWordBtn');
        this.addWordModal = document.getElementById('addWordModal');
        this.addWordForm = document.getElementById('addWordForm');
        this.closeModal = document.getElementById('closeModal');
        this.cancelAdd = document.getElementById('cancelAdd');
        this.categoriesList = document.getElementById('categoriesList');
        this.toast = document.getElementById('toast');
        
        this.initializeEventListeners();
        this.loadCategories();
    }

    initializeEventListeners() {
        // Search functionality
        this.searchBtn.addEventListener('click', () => this.performSearch());
        this.searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.performSearch();
            }
        });

        // Real-time search as user types
        this.searchInput.addEventListener('input', () => {
            const term = this.searchInput.value.trim();
            if (term.length > 2) {
                clearTimeout(this.searchTimeout);
                this.searchTimeout = setTimeout(() => {
                    this.performSearch();
                }, 500);
            } else if (term.length === 0) {
                this.showWelcomeSection();
            }
        });

        // Modal functionality
        this.addWordBtn.addEventListener('click', () => this.showAddWordModal());
        this.closeModal.addEventListener('click', () => this.hideAddWordModal());
        this.cancelAdd.addEventListener('click', () => this.hideAddWordModal());
        
        // Random word functionality
        this.randomWordBtn.addEventListener('click', () => this.getRandomWord());

        // Form submission
        this.addWordForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.addNewWord();
        });

        // Close modal when clicking outside
        this.addWordModal.addEventListener('click', (e) => {
            if (e.target === this.addWordModal) {
                this.hideAddWordModal();
            }
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.hideAddWordModal();
            }
            if (e.ctrlKey && e.key === 'k') {
                e.preventDefault();
                this.searchInput.focus();
            }
        });
    }

    async performSearch() {
        const term = this.searchInput.value.trim();
        if (!term) {
            this.showToast('يرجى إدخال كلمة للبحث / Please enter a word to search', 'error');
            return;
        }

        const searchType = document.querySelector('input[name="searchType"]:checked').value;
        
        this.showLoading();
        this.hideWelcomeSection();

        try {
            const response = await fetch('/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    term: term,
                    type: searchType
                })
            });

            const data = await response.json();
            
            if (response.ok) {
                this.displaySearchResults(data);
            } else {
                this.showToast(data.error || 'حدث خطأ في البحث / Search error occurred', 'error');
            }
        } catch (error) {
            console.error('Search error:', error);
            this.showToast('خطأ في الاتصال / Connection error', 'error');
        } finally {
            this.hideLoading();
        }
    }

    displaySearchResults(data) {
        this.searchResults.innerHTML = '';

        if (data.results.length === 0) {
            this.searchResults.innerHTML = `
                <div class="no-results">
                    <div class="no-results-icon">
                        <i class="fas fa-search"></i>
                    </div>
                    <h3>لم يتم العثور على نتائج</h3>
                    <p>No results found for "${data.search_term}"</p>
                    <button class="btn btn-primary" onclick="app.showAddWordModal()">
                        <i class="fas fa-plus"></i>
                        إضافة هذه الكلمة / Add this word
                    </button>
                </div>
            `;
            return;
        }

        const resultsHeader = document.createElement('div');
        resultsHeader.className = 'results-header';
        resultsHeader.innerHTML = `
            <h3>نتائج البحث / Search Results (${data.count})</h3>
            <p>البحث عن: "${data.search_term}" / Searching for: "${data.search_term}"</p>
        `;
        this.searchResults.appendChild(resultsHeader);

        data.results.forEach((word, index) => {
            const wordCard = this.createWordCard(word, index);
            this.searchResults.appendChild(wordCard);
        });
    }

    createWordCard(word, index) {
        const card = document.createElement('div');
        card.className = 'word-card';
        card.style.animationDelay = `${index * 0.1}s`;

        card.innerHTML = `
            <div class="word-header">
                <div class="word-main">
                    <div class="arabic-word">${word.arabic_word}</div>
                    <div class="english-word">${word.english_word}</div>
                    ${word.pronunciation ? `<div class="pronunciation">[${word.pronunciation}]</div>` : ''}
                </div>
                <div class="word-meta">
                    ${word.part_of_speech ? `<span class="part-of-speech">${word.part_of_speech}</span>` : ''}
                    ${word.category ? `<div class="category">${word.category}</div>` : ''}
                </div>
            </div>
            
            ${word.definition_ar || word.definition_en ? `
                <div class="definitions">
                    ${word.definition_ar ? `
                        <div class="definition">
                            <div class="definition-label">التعريف:</div>
                            <div class="definition-text">${word.definition_ar}</div>
                        </div>
                    ` : ''}
                    ${word.definition_en ? `
                        <div class="definition">
                            <div class="definition-label">Definition:</div>
                            <div class="definition-text">${word.definition_en}</div>
                        </div>
                    ` : ''}
                </div>
            ` : ''}
            
            ${word.example_ar || word.example_en ? `
                <div class="examples">
                    ${word.example_ar ? `
                        <div class="example">
                            <div class="example-text">${word.example_ar}</div>
                        </div>
                    ` : ''}
                    ${word.example_en ? `
                        <div class="example">
                            <div class="example-text">${word.example_en}</div>
                        </div>
                    ` : ''}
                </div>
            ` : ''}
        `;

        return card;
    }

    async getRandomWord() {
        this.showLoading();
        this.hideWelcomeSection();

        try {
            const response = await fetch('/random_word');
            const data = await response.json();

            if (response.ok) {
                this.searchResults.innerHTML = '';
                const resultsHeader = document.createElement('div');
                resultsHeader.className = 'results-header';
                resultsHeader.innerHTML = `
                    <h3>كلمة عشوائية / Random Word</h3>
                    <p>تعلم كلمة جديدة اليوم / Learn a new word today</p>
                `;
                this.searchResults.appendChild(resultsHeader);

                const wordCard = this.createWordCard(data, 0);
                this.searchResults.appendChild(wordCard);
            } else {
                this.showToast(data.error || 'خطأ في جلب الكلمة / Error fetching word', 'error');
            }
        } catch (error) {
            console.error('Random word error:', error);
            this.showToast('خطأ في الاتصال / Connection error', 'error');
        } finally {
            this.hideLoading();
        }
    }

    async loadCategories() {
        try {
            const response = await fetch('/categories');
            const data = await response.json();

            if (response.ok && data.categories.length > 0) {
                this.categoriesList.innerHTML = '';
                data.categories.forEach(category => {
                    const categoryTag = document.createElement('span');
                    categoryTag.className = 'category-tag';
                    categoryTag.textContent = category;
                    categoryTag.addEventListener('click', () => {
                        this.searchInput.value = category;
                        this.performSearch();
                    });
                    this.categoriesList.appendChild(categoryTag);
                });
            }
        } catch (error) {
            console.error('Categories loading error:', error);
        }
    }

    showAddWordModal() {
        this.addWordModal.style.display = 'block';
        document.body.style.overflow = 'hidden';
        
        // Pre-fill with search term if available
        const searchTerm = this.searchInput.value.trim();
        if (searchTerm) {
            // Detect if search term is Arabic or English
            const isArabic = /[\u0600-\u06FF]/.test(searchTerm);
            if (isArabic) {
                document.getElementById('arabicWord').value = searchTerm;
            } else {
                document.getElementById('englishWord').value = searchTerm;
            }
        }
    }

    hideAddWordModal() {
        this.addWordModal.style.display = 'none';
        document.body.style.overflow = 'auto';
        this.addWordForm.reset();
    }

    async addNewWord() {
        const formData = {
            arabic_word: document.getElementById('arabicWord').value.trim(),
            english_word: document.getElementById('englishWord').value.trim(),
            pronunciation: document.getElementById('pronunciation').value.trim(),
            part_of_speech: document.getElementById('partOfSpeech').value,
            definition_ar: document.getElementById('definitionAr').value.trim(),
            definition_en: document.getElementById('definitionEn').value.trim(),
            example_ar: document.getElementById('exampleAr').value.trim(),
            example_en: document.getElementById('exampleEn').value.trim(),
            category: document.getElementById('category').value.trim(),
            difficulty_level: parseInt(document.getElementById('difficultyLevel').value)
        };

        if (!formData.arabic_word || !formData.english_word) {
            this.showToast('الكلمة العربية والإنجليزية مطلوبة / Arabic and English words are required', 'error');
            return;
        }

        try {
            const response = await fetch('/add_word', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();

            if (response.ok) {
                this.showToast('تم إضافة الكلمة بنجاح / Word added successfully');
                this.hideAddWordModal();
                this.loadCategories(); // Refresh categories
                
                // Search for the newly added word
                this.searchInput.value = formData.arabic_word;
                this.performSearch();
            } else {
                this.showToast(data.error || 'خطأ في إضافة الكلمة / Error adding word', 'error');
            }
        } catch (error) {
            console.error('Add word error:', error);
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
        this.searchResults.innerHTML = '';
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

// Additional CSS for no-results styling
const additionalStyles = `
    .results-header {
        text-align: center;
        margin-bottom: 30px;
        padding: 20px;
        background: rgba(102, 126, 234, 0.1);
        border-radius: 12px;
    }
    
    .results-header h3 {
        color: #2d3748;
        margin-bottom: 8px;
        font-size: 1.5rem;
    }
    
    .results-header p {
        color: #718096;
        font-size: 1rem;
    }
    
    .no-results {
        text-align: center;
        padding: 60px 20px;
        background: rgba(255, 255, 255, 0.95);
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    }
    
    .no-results-icon {
        font-size: 3rem;
        color: #cbd5e0;
        margin-bottom: 20px;
    }
    
    .no-results h3 {
        color: #4a5568;
        margin-bottom: 10px;
        font-size: 1.5rem;
    }
    
    .no-results p {
        color: #718096;
        margin-bottom: 25px;
        font-size: 1.1rem;
    }
`;

// Add additional styles to the page
const styleSheet = document.createElement('style');
styleSheet.textContent = additionalStyles;
document.head.appendChild(styleSheet);

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new DictionaryApp();
    
    // Add keyboard shortcut info to the page
    console.log('Dictionary App Shortcuts:');
    console.log('Ctrl+K: Focus search input');
    console.log('Escape: Close modal');
    console.log('Enter: Search');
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

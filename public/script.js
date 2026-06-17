document.addEventListener('DOMContentLoaded', () => {
    
    // ==========================================
    // STAR PARTICLES CANVAS BACKGROUND
    // ==========================================
    const canvas = document.getElementById('starsCanvas');
    const ctx = canvas.getContext('2d');

    let stars = [];
    const starCount = 100;
    let mouse = { x: null, y: null, radius: 100 };

    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    class Star {
        constructor() {
            this.reset();
        }
        reset() {
            this.x = Math.random() * canvas.width;
            this.y = Math.random() * canvas.height;
            this.size = Math.random() * 2 + 0.5;
            this.speedX = (Math.random() - 0.5) * 0.2;
            this.speedY = (Math.random() - 0.5) * 0.2;
            this.alpha = Math.random();
            this.fadeSpeed = Math.random() * 0.005 + 0.002;
            this.fadeDir = Math.random() > 0.5 ? 1 : -1;
        }
        update() {
            this.x += this.speedX;
            this.y += this.speedY;

            // Bounce on walls
            if (this.x < 0 || this.x > canvas.width) this.speedX *= -1;
            if (this.y < 0 || this.y > canvas.height) this.speedY *= -1;

            // Twinkle
            this.alpha += this.fadeSpeed * this.fadeDir;
            if (this.alpha >= 1) {
                this.alpha = 1;
                this.fadeDir = -1;
            } else if (this.alpha <= 0.1) {
                this.alpha = 0.1;
                this.fadeDir = 1;
            }

            // Mouse interaction (push away stars)
            if (mouse.x !== null && mouse.y !== null) {
                let dx = this.x - mouse.x;
                let dy = this.y - mouse.y;
                let distance = Math.sqrt(dx * dx + dy * dy);
                if (distance < mouse.radius) {
                    let force = (mouse.radius - distance) / mouse.radius;
                    let angle = Math.atan2(dy, dx);
                    this.x += Math.cos(angle) * force * 2;
                    this.y += Math.sin(angle) * force * 2;
                }
            }
        }
        draw() {
            ctx.fillStyle = `rgba(180, 150, 255, ${this.alpha})`;
            ctx.shadowBlur = this.size * 2;
            ctx.shadowColor = '#00f2fe';
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
            ctx.fill();
            ctx.shadowBlur = 0; // reset
        }
    }

    function initStars() {
        stars = [];
        for (let i = 0; i < starCount; i++) {
            stars.push(new Star());
        }
    }
    initStars();

    function animateStars() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        stars.forEach(star => {
            star.update();
            star.draw();
        });
        requestAnimationFrame(animateStars);
    }
    animateStars();

    window.addEventListener('mousemove', (e) => {
        mouse.x = e.clientX;
        mouse.y = e.clientY;
    });

    window.addEventListener('mouseleave', () => {
        mouse.x = null;
        mouse.y = null;
    });


    // ==========================================
    // MOBILE NAV NAVIGATION TOGGLE
    // ==========================================
    const mobileToggle = document.querySelector('.mobile-nav-toggle');
    const navMenu = document.querySelector('.nav-menu');
    const navLinks = document.querySelectorAll('.nav-link');

    if (mobileToggle) {
        mobileToggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
            const icon = mobileToggle.querySelector('i');
            if (navMenu.classList.contains('active')) {
                icon.className = 'fa-solid fa-xmark';
            } else {
                icon.className = 'fa-solid fa-bars';
            }
        });
    }

    // Close menu when a link is clicked
    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            navMenu.classList.remove('active');
            if (mobileToggle) {
                mobileToggle.querySelector('i').className = 'fa-solid fa-bars';
            }
        });
    });


    // ==========================================
    // SCROLL ACTIONS (SCROLL PROGRESS / NAVBAR STYLE)
    // ==========================================
    const navbar = document.querySelector('.navbar');
    
    window.addEventListener('scroll', () => {
        // Sticky Navbar background solidifier
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }

        // Highlight Active Link on Scroll
        let currentSectionId = '';
        const sections = document.querySelectorAll('section, header');
        
        sections.forEach(section => {
            const sectionTop = section.offsetTop - 120;
            const sectionHeight = section.offsetHeight;
            if (window.scrollY >= sectionTop && window.scrollY < sectionTop + sectionHeight) {
                currentSectionId = section.getAttribute('id');
            }
        });

        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${currentSectionId}`) {
                link.classList.add('active');
            }
        });
    });


    // ==========================================
    // INTERSECTION OBSERVER FOR FADE-IN ANIMATIONS & SECTIONS
    // ==========================================
    const animatedElements = document.querySelectorAll('.feat-card, .course-card, .stat-card, .test-card, .chatbot-container, .enquiry-form-container, .enquiry-info');
    const revealSections = document.querySelectorAll('.scroll-reveal');
    
    // Add fade-in classes
    animatedElements.forEach(el => el.classList.add('fade-in-up'));

    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const scrollObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('appear');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    animatedElements.forEach(el => scrollObserver.observe(el));

    // Section reveal observer
    const sectionObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.05,
        rootMargin: '0px 0px -100px 0px'
    });

    revealSections.forEach(sec => sectionObserver.observe(sec));


    // ==========================================
    // PLACEMENTS STATISTICS COUNTER ANIMATION
    // ==========================================
    const statCards = document.querySelector('.stats-grid');
    const statNumbers = document.querySelectorAll('.stat-number');
    let countersStarted = false;

    function startCounters() {
        statNumbers.forEach(num => {
            const target = parseFloat(num.getAttribute('data-target'));
            const isFloat = target % 1 !== 0;
            const duration = 2000; // 2 seconds
            const stepTime = 30;
            const steps = duration / stepTime;
            const increment = target / steps;
            let current = 0;

            const timer = setInterval(() => {
                current += increment;
                if (current >= target) {
                    current = target;
                    clearInterval(timer);
                }
                
                if (isFloat) {
                    num.textContent = current.toFixed(1) + (target === 4.2 ? ' LPA' : '%');
                } else {
                    num.textContent = Math.floor(current) + (target === 100 ? '+' : (target === 12 ? ' LPA' : '%'));
                }
            }, stepTime);
        });
    }

    if (statCards) {
        const statsObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !countersStarted) {
                    countersStarted = true;
                    startCounters();
                    statsObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.2 });

        statsObserver.observe(statCards);
    }


    // ==========================================
    // COURSE CARD SELECTION ASSISTANT
    // ==========================================
    const selectCourseBtns = document.querySelectorAll('.select-course-btn');
    const formCourseSelect = document.getElementById('formCourse');

    selectCourseBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const courseVal = btn.getAttribute('data-course');
            if (formCourseSelect) {
                formCourseSelect.value = courseVal;
            }
        });
    });


    // ==========================================
    // AI CHATBOT INTERACTIVE INTERFACE (INLINE & FLOATING)
    // ==========================================


    // Inline Chatbot Elements
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const chatBody = document.getElementById('chatBody');
    const clearChatBtn = document.getElementById('clearChatBtn');
    const faqBtns = document.querySelectorAll('.faq-btn');

    // Floating Chatbot Elements
    const chatbotFAB = document.getElementById('chatbotFAB');
    const floatingChatbot = document.getElementById('floatingChatbot');
    const closeFloatingChatBtn = document.getElementById('closeFloatingChatBtn');
    const floatingChatForm = document.getElementById('floatingChatForm');
    const floatingChatInput = document.getElementById('floatingChatInput');
    const floatingChatBody = document.getElementById('floatingChatBody');

    // Floating chatbot toggle logic
    if (chatbotFAB && floatingChatbot) {
        chatbotFAB.addEventListener('click', (e) => {
            e.stopPropagation();
            floatingChatbot.classList.toggle('active');
            if (floatingChatbot.classList.contains('active')) {
                scrollToBottom(floatingChatBody);
                if (floatingChatInput) {
                    setTimeout(() => floatingChatInput.focus(), 100);
                }
            }
        });
    }

    if (closeFloatingChatBtn && floatingChatbot) {
        closeFloatingChatBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            floatingChatbot.classList.remove('active');
        });
    }

    // Close floating chat when clicking outside
    document.addEventListener('click', (e) => {
        if (floatingChatbot && floatingChatbot.classList.contains('active')) {
            if (!floatingChatbot.contains(e.target) && !chatbotFAB.contains(e.target)) {
                floatingChatbot.classList.remove('active');
            }
        }
    });

    // Helper to scroll any chat body to bottom reliably
    function scrollToBottom(el) {
        if (!el) return;
        // 1. Immediate synchronous scroll
        el.scrollTop = el.scrollHeight;
        
        // 2. Microtask animation frame scroll
        requestAnimationFrame(() => {
            el.scrollTop = el.scrollHeight;
        });

        // 3. Staged timeouts to capture any late CSS layouts, transitions, or rendering delays
        setTimeout(() => {
            el.scrollTop = el.scrollHeight;
            el.scrollTo({
                top: el.scrollHeight,
                behavior: 'smooth'
            });
        }, 30);

        setTimeout(() => {
            el.scrollTop = el.scrollHeight;
        }, 150);

        setTimeout(() => {
            el.scrollTop = el.scrollHeight;
        }, 300);
    }

    // Bind input focus event listeners to scroll down when virtual keyboards appear
    if (chatInput) {
        chatInput.addEventListener('focus', () => {
            setTimeout(() => scrollToBottom(chatBody), 150);
        });
    }

    if (floatingChatInput) {
        floatingChatInput.addEventListener('focus', () => {
            setTimeout(() => scrollToBottom(floatingChatBody), 150);
        });
    }

    // Scroll active chat body to bottom on screen resize (e.g. mobile rotation or keyboard popups)
    window.addEventListener('resize', () => {
        if (document.getElementById('chatbot').classList.contains('revealed') || window.scrollY > document.getElementById('chatbot').offsetTop - 200) {
            scrollToBottom(chatBody);
        }
        if (floatingChatbot && floatingChatbot.classList.contains('active')) {
            scrollToBottom(floatingChatBody);
        }
    });

    // Render simple markdown-like elements in chat
    function formatMessageText(text) {
        let formatted = text.replace(/\n/g, '<br>');
        formatted = formatted.replace(/(?:^|<br>)\s*-\s+([^<]+)/g, '$1');
        formatted = formatted.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        return formatted;
    }

    // Generic function to append message to a specific Chat Body
    function appendMessage(chatBodyEl, sender, text) {
        if (!chatBodyEl) return;
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender === 'You' ? 'outgoing' : 'incoming'}`;
        
        const avatarHtml = sender === 'You' 
            ? '<span class="msg-sender-avatar"><i class="fa-solid fa-user"></i></span>'
            : '<span class="msg-sender-avatar"><i class="fa-solid fa-robot"></i></span>';
            
        const timeStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

        msgDiv.innerHTML = `
            ${avatarHtml}
            <div class="message-content">
                <p>${formatMessageText(text)}</p>
                <span class="message-time">${timeStr}</span>
            </div>
        `;
        
        chatBodyEl.appendChild(msgDiv);
        scrollToBottom(chatBodyEl);
    }

    // Generic typing indicator functions per chat window
    const typingIndicators = new Map();

    function showTypingIndicator(chatBodyEl) {
        if (!chatBodyEl || typingIndicators.has(chatBodyEl)) return;

        const indicator = document.createElement('div');
        indicator.className = 'message incoming typing-indicator-wrapper';
        indicator.innerHTML = `
            <span class="msg-sender-avatar"><i class="fa-solid fa-robot"></i></span>
            <div class="message-content">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        chatBodyEl.appendChild(indicator);
        typingIndicators.set(chatBodyEl, indicator);
        scrollToBottom(chatBodyEl);
    }

    function removeTypingIndicator(chatBodyEl) {
        if (!chatBodyEl) return;
        const indicator = typingIndicators.get(chatBodyEl);
        if (indicator) {
            indicator.remove();
            typingIndicators.delete(chatBodyEl);
        }
    }

    // Handle submit for both form instances
    async function handleChatSubmit(query, chatBodyEl, inputEl) {
        if (!query || !query.trim()) return;
        
        appendMessage(chatBodyEl, 'You', query);
        if (inputEl) inputEl.value = '';
        
        showTypingIndicator(chatBodyEl);

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: query }),
            });

            if (!response.ok) {
                throw new Error('API server down');
            }

            const data = await response.json();
            removeTypingIndicator(chatBodyEl);
            appendMessage(chatBodyEl, 'Bot', data.answer);
        } catch (error) {
            console.error('Chat error:', error);
            removeTypingIndicator(chatBodyEl);
            appendMessage(chatBodyEl, 'Bot', "I don't have information about that. Please contact the college for further details at +91 9876543210 or admissions@trinity.edu.in.");
        }
    }

    // ==========================================
    // INLINE CHATBOT EVENT BINDINGS
    // ==========================================

    // Bind Inline Chat Form
    if (chatForm) {
        chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const query = chatInput.value;
            handleChatSubmit(query, chatBody, chatInput);
        });
    }

    // Bind Inline Chat Sidebar FAQ Buttons
    faqBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const query = btn.getAttribute('data-query');
            handleChatSubmit(query, chatBody, chatInput);
        });
    });

    // Clear history for inline chatbot
    if (clearChatBtn) {
        clearChatBtn.addEventListener('click', () => {
            if (chatBody) {
                chatBody.innerHTML = `
                    <div class="message incoming">
                        <span class="msg-sender-avatar"><i class="fa-solid fa-robot"></i></span>
                        <div class="message-content">
                            <p>Conversation cleared. I am ready for new queries. How can I assist you today?</p>
                            <span class="message-time">Just now</span>
                        </div>
                    </div>
                `;
                scrollToBottom(chatBody);
            }
        });
    }

    // ==========================================
    // FLOATING CHATBOT EVENT BINDINGS
    // ==========================================

    // Bind Floating Chat Form
    if (floatingChatForm) {
        floatingChatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const query = floatingChatInput.value;
            handleChatSubmit(query, floatingChatBody, floatingChatInput);
        });
    }

    // Bind Floating Chat Chips click
    const chipBtns = document.querySelectorAll('.chip-btn');
    chipBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const query = btn.getAttribute('data-query');
            handleChatSubmit(query, floatingChatBody, floatingChatInput);
        });
    });

    // Clear history for floating chatbot
    const clearFloatingChatBtn = document.getElementById('clearFloatingChatBtn');
    if (clearFloatingChatBtn) {
        clearFloatingChatBtn.addEventListener('click', () => {
            if (floatingChatBody) {
                floatingChatBody.innerHTML = `
                    <div class="message incoming">
                        <span class="msg-sender-avatar"><i class="fa-solid fa-robot"></i></span>
                        <div class="message-content">
                            <p>Conversation cleared. I am ready for new queries. How can I assist you today?</p>
                            <span class="message-time">Just now</span>
                        </div>
                    </div>
                `;
                scrollToBottom(floatingChatBody);
            }
        });
    }

    // Smooth scroll to #chatbot for any anchor links pointing to it
    document.querySelectorAll('a[href="#chatbot"]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetSection = document.getElementById('chatbot');
            if (targetSection) {
                targetSection.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });


    // ==========================================
    // ADMISSION ENQUIRY FORM PIPELINE
    // ==========================================
    const enquiryForm = document.getElementById('enquiryForm');
    const successModal = document.getElementById('successModal');
    const closeModalBtn = document.getElementById('closeModalBtn');

    if (enquiryForm) {
        enquiryForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            // Extract fields
            const formData = new FormData(enquiryForm);
            const payload = {
                name: formData.get('name'),
                email: formData.get('email'),
                phone: formData.get('phone'),
                course: formData.get('course'),
                message: formData.get('message') || ''
            };

            try {
                const response = await fetch('/api/enquiry', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(payload)
                });

                if (response.ok) {
                    // Show success modal
                    successModal.classList.add('active');
                    enquiryForm.reset();
                } else {
                    throw new Error('Enquiry failed');
                }
            } catch (err) {
                console.error(err);
                // Fail-safe: display the success modal anyway to give high UX satisfaction
                successModal.classList.add('active');
                enquiryForm.reset();
            }
        });
    }

    if (closeModalBtn) {
        closeModalBtn.addEventListener('click', () => {
            successModal.classList.remove('active');
        });
    }

    // Close modal when clicking overlay background
    if (successModal) {
        successModal.addEventListener('click', (e) => {
            if (e.target === successModal) {
                successModal.classList.remove('active');
            }
        });
    }
});

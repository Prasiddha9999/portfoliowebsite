/*
* Portfolio Website - Prasiddha Regmi
* Main JavaScript File - Enhanced for Mobile and Modern Design
*/

// Wait for the DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize AOS Animation Library
    AOS.init({
        duration: 400,
        once: true,
        mirror: false,
        offset: 50
    });

    // Typed.js for animated text in hero section with dynamic expertise
    // Only initialize if Typed.js library is loaded and element exists
    if (typeof Typed !== 'undefined') {
        const typedTextElement = document.querySelector('.typed-text');
        if (typedTextElement) {
            const expertiseStrings = window.expertiseData || [
                'Full Stack Developer',
                'Python Expert',
                'Django Specialist',
                'Web Application Developer'
            ];

            const options = {
                strings: expertiseStrings,
                typeSpeed: 50,
                backSpeed: 30,
                backDelay: 2000,
                loop: true,
                showCursor: false,
                autoInsertCss: false,
                contentType: 'text'
            };

            const typed = new Typed('.typed-text', options);
        }
    }

    // Interests toggle button text update
    const interestsToggleBtn = document.querySelector('.interests-toggle-btn');
    if (interestsToggleBtn) {
        const toggleText = interestsToggleBtn.querySelector('.toggle-text');
        const interestsContent = document.getElementById('interestsContent');
        
        if (interestsContent) {
            interestsContent.addEventListener('show.bs.collapse', function () {
                if (toggleText) {
                    toggleText.textContent = 'Hide My Interests';
                }
            });
            
            interestsContent.addEventListener('hide.bs.collapse', function () {
                if (toggleText) {
                    toggleText.textContent = 'Show My Interests';
                }
            });
        }
    }

    // Navbar scroll effect - navbar is always fixed now
    const navbar = document.querySelector('.navbar');

    // Navbar is always fixed, so we can add scrolled class for any scroll
    // This allows for potential future styling changes if needed
    window.addEventListener('scroll', function() {
        if (window.scrollY > 10) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }

        // Back to top button visibility
        const backToTop = document.querySelector('.back-to-top');
        if (window.scrollY > 300) {
            backToTop.classList.add('active');
        } else {
            backToTop.classList.remove('active');
        }
    });

    // Back to top button functionality
    const backToTopButton = document.getElementById('back-to-top');
    if (backToTopButton) {
        backToTopButton.addEventListener('click', function() {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }

    // Scroll-triggered animations for elements
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0) scale(1)';
                entry.target.classList.add('animated');
            }
        });
    }, observerOptions);

    // Observe skill cards for stagger animation
    document.querySelectorAll('.skill-card').forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px) scale(0.9)';
        card.style.transition = `all 0.6s cubic-bezier(0.4, 0, 0.2, 1) ${index * 0.05}s`;
        observer.observe(card);
    });

    // Observe project cards
    document.querySelectorAll('.project-card').forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(40px) scale(0.95)';
        card.style.transition = `all 0.7s cubic-bezier(0.4, 0, 0.2, 1) ${index * 0.1}s`;
        observer.observe(card);
    });

    // Observe section titles
    document.querySelectorAll('.section-title').forEach(title => {
        title.style.opacity = '0';
        title.style.transform = 'translateY(30px)';
        title.style.transition = 'all 0.8s ease-out';
        observer.observe(title);
    });

    // Smooth scrolling for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();

            const targetId = this.getAttribute('href');
            if (targetId === '#') return;

            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 70,
                    behavior: 'smooth'
                });

                // Update active nav link
                document.querySelectorAll('.nav-link').forEach(navLink => {
                    navLink.classList.remove('active');
                });
                this.classList.add('active');
            }
        });
    });

    // Update active nav link on scroll
    window.addEventListener('scroll', function() {
        let current = '';
        const sections = document.querySelectorAll('section');

        sections.forEach(section => {
            const sectionTop = section.offsetTop;

            if (window.scrollY >= (sectionTop - 100)) {
                current = section.getAttribute('id');
            }
        });

        document.querySelectorAll('.nav-link').forEach(navLink => {
            navLink.classList.remove('active');
            if (navLink.getAttribute('href') === `#${current}`) {
                navLink.classList.add('active');
            }
        });
    });

    // Contact form submits directly to server - no JavaScript handling needed

    // Load More Projects functionality
    const loadMoreBtn = document.getElementById('load-more-projects');
    if (loadMoreBtn) {
        loadMoreBtn.addEventListener('click', function() {
            const hiddenProjects = document.querySelectorAll('.hidden-project');
            let projectsToShow = 3; // Show 3 more projects at a time
            let shownCount = 0;

            hiddenProjects.forEach((project) => {
                if (shownCount < projectsToShow && project.style.display === 'none') {
                    // Show the project with animation
                    project.style.display = 'block';

                    // Trigger animation after a small delay
                    setTimeout(() => {
                        project.classList.add('show');

                        // Initialize AOS for newly shown projects
                        if (typeof AOS !== 'undefined') {
                            AOS.refresh();
                        }
                    }, 100 * shownCount);

                    shownCount++;
                }
            });

            // Check if all projects are now visible
            const remainingHidden = Array.from(hiddenProjects).filter(
                project => project.style.display === 'none'
            );

            if (remainingHidden.length === 0) {
                // Hide the load more button with animation
                this.style.transform = 'scale(0.8)';
                this.style.opacity = '0.5';

                setTimeout(() => {
                    this.style.display = 'none';
                }, 300);
            }
        });
    }

    // Theme Switcher with improved mobile support
    const themeSwitcher = document.getElementById('theme-switcher');
    const themeSwitcherMobile = document.getElementById('theme-switcher-mobile');
    let darkMode = localStorage.getItem('darkMode') === 'enabled';

    // Function to update all theme switcher icons
    const updateThemeIcons = (enable) => {
        const icons = [];
        if (themeSwitcher) {
            const icon = themeSwitcher.querySelector('i');
            if (icon) icons.push({ element: icon, container: themeSwitcher });
        }
        if (themeSwitcherMobile) {
            const icon = themeSwitcherMobile.querySelector('i');
            if (icon) icons.push({ element: icon, container: themeSwitcherMobile });
        }

        icons.forEach(({ element, container }) => {
            if (enable) {
                element.classList.remove('fa-moon');
                element.classList.add('fa-sun');
                container.classList.add('active');
            } else {
                element.classList.remove('fa-sun');
                element.classList.add('fa-moon');
                container.classList.remove('active');
            }
        });
    };

    // Function to apply dark mode
    const applyDarkMode = (enable) => {
        if (enable) {
            // Apply to both HTML and body elements for complete coverage
            document.documentElement.classList.add('dark-mode');
            document.body.classList.add('dark-mode');
            const htmlRoot = document.getElementById('html-root');
            if (htmlRoot) htmlRoot.classList.add('dark-mode');

            // Update icons
            updateThemeIcons(true);

            // Store preference
            localStorage.setItem('darkMode', 'enabled');

            // Add meta theme-color for mobile browsers
            let metaThemeColor = document.querySelector('meta[name="theme-color"]');
            if (!metaThemeColor) {
                metaThemeColor = document.createElement('meta');
                metaThemeColor.name = 'theme-color';
                document.head.appendChild(metaThemeColor);
            }
            metaThemeColor.content = '#121a2e';
        } else {
            // Remove from both HTML and body elements
            document.documentElement.classList.remove('dark-mode');
            document.body.classList.remove('dark-mode');
            const htmlRoot = document.getElementById('html-root');
            if (htmlRoot) htmlRoot.classList.remove('dark-mode');

            // Update icons
            updateThemeIcons(false);

            // Clear preference
            localStorage.setItem('darkMode', null);

            // Update meta theme-color
            let metaThemeColor = document.querySelector('meta[name="theme-color"]');
            if (metaThemeColor) {
                metaThemeColor.content = '#ffffff';
            }
        }
    };

    // Apply dark mode if it was enabled previously
    applyDarkMode(darkMode);

    // Check for system preference
    const prefersDarkScheme = window.matchMedia('(prefers-color-scheme: dark)');
    if (!localStorage.getItem('darkMode') && prefersDarkScheme.matches) {
        applyDarkMode(true);
        darkMode = true;
    }

    // Listen for theme switcher clicks (desktop)
    if (themeSwitcher) {
        themeSwitcher.addEventListener('click', function() {
            darkMode = !darkMode;
            applyDarkMode(darkMode);
        });
    }

    // Listen for theme switcher clicks (mobile)
    if (themeSwitcherMobile) {
        themeSwitcherMobile.addEventListener('click', function() {
            darkMode = !darkMode;
            applyDarkMode(darkMode);
            // Close navbar after switching theme on mobile
            const navbarCollapse = document.querySelector('.navbar-collapse');
            if (navbarCollapse && navbarCollapse.classList.contains('show')) {
                const bsCollapse = new bootstrap.Collapse(navbarCollapse, {
                    toggle: false
                });
                bsCollapse.hide();
            }
        });
    }

    // Listen for system preference changes
    prefersDarkScheme.addEventListener('change', (e) => {
        if (!localStorage.getItem('darkMode')) {
            applyDarkMode(e.matches);
            darkMode = e.matches;
        }
    });

    // Floating Action Button - Removed
    // const floatingActionBtn = document.getElementById('floating-action-btn');
    // const floatingActionMenu = document.getElementById('floating-action-menu');

    // if (floatingActionBtn && floatingActionMenu) {
    //     floatingActionBtn.addEventListener('click', function() {
    //         floatingActionMenu.classList.toggle('active');
    //         floatingActionBtn.classList.toggle('active');

    //         if (floatingActionBtn.classList.contains('active')) {
    //             floatingActionBtn.innerHTML = '<i class="fas fa-times"></i>';
    //         } else {
    //             floatingActionBtn.innerHTML = '<i class="fas fa-plus"></i>';
    //         }
    //     });
    // }

    // Mobile navbar behavior - close when clicking outside
    const navbarCollapse = document.querySelector('.navbar-collapse');
    const navbarToggler = document.querySelector('.navbar-toggler');

    if (navbarCollapse && navbarToggler) {
        // Close navbar when clicking outside
        document.addEventListener('click', function(event) {
            const isClickInsideNav = navbarCollapse.contains(event.target) || navbarToggler.contains(event.target);
            const isNavbarOpen = navbarCollapse.classList.contains('show');

            if (!isClickInsideNav && isNavbarOpen) {
                // Use Bootstrap's collapse method to close the navbar
                const bsCollapse = new bootstrap.Collapse(navbarCollapse, {
                    toggle: false
                });
                bsCollapse.hide();
            }
        });

        // Close navbar when clicking on nav links (mobile)
        document.querySelectorAll('.navbar-nav .nav-link').forEach(link => {
            link.addEventListener('click', function() {
                if (navbarCollapse.classList.contains('show')) {
                    const bsCollapse = new bootstrap.Collapse(navbarCollapse, {
                        toggle: false
                    });
                    bsCollapse.hide();
                }
            });
        });
    }

    // ===== CHAT FUNCTIONALITY =====
    const chatIconBtn = document.getElementById('chat-icon-btn');
    const chatPanel = document.getElementById('chat-panel');
    const chatCloseBtn = document.getElementById('chat-close-btn');
    const chatOverlay = document.getElementById('chat-overlay');
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');
    const chatSendBtn = document.getElementById('chat-send-btn');
    const chatBadge = document.getElementById('chat-badge');

    // Function to open chat panel
    function openChat() {
        chatPanel.classList.add('active');
        chatOverlay.classList.add('active');
        chatInput.focus();
        // Hide badge when chat is opened
        if (chatBadge) {
            chatBadge.style.display = 'none';
        }
    }

    // Function to close chat panel
    function closeChat() {
        chatPanel.classList.remove('active');
        chatOverlay.classList.remove('active');
    }

    // Open chat when icon is clicked
    if (chatIconBtn) {
        chatIconBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            if (chatPanel.classList.contains('active')) {
                closeChat();
            } else {
                openChat();
            }
        });
    }

    // Close chat when close button is clicked
    if (chatCloseBtn) {
        chatCloseBtn.addEventListener('click', closeChat);
    }

    // Close chat when overlay is clicked (mobile)
    if (chatOverlay) {
        chatOverlay.addEventListener('click', closeChat);
    }

    // Prevent closing when clicking inside chat panel
    if (chatPanel) {
        chatPanel.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }

    // Function to add message to chat
    function addMessage(message, isUser = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${isUser ? 'user-message' : 'bot-message'}`;
        
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        if (isUser) {
            avatarDiv.innerHTML = '<i class="fas fa-user"></i>';
        } else {
            // Use agent photo from chat config or profile image if available, otherwise use robot icon
            const initialAvatar = document.querySelector('.chat-message.bot-message .message-avatar img');
            if (initialAvatar) {
                const img = document.createElement('img');
                img.src = initialAvatar.src;
                img.alt = 'Agent';
                img.style.cssText = 'width: 100%; height: 100%; object-fit: cover; border-radius: 50%;';
                avatarDiv.appendChild(img);
            } else {
                avatarDiv.innerHTML = '<i class="fas fa-robot"></i>';
            }
        }
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        const p = document.createElement('p');
        p.textContent = message;
        contentDiv.appendChild(p);
        
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(contentDiv);
        
        chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return messageDiv;
    }

    // Function to show loading indicator
    function showLoading() {
        const loadingDiv = document.createElement('div');
        loadingDiv.className = 'chat-message bot-message loading';
        loadingDiv.id = 'loading-message';
        
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        // Use agent photo from chat config or profile image if available, otherwise use robot icon
        const initialAvatar = document.querySelector('.chat-message.bot-message .message-avatar img');
        if (initialAvatar) {
            const img = document.createElement('img');
            img.src = initialAvatar.src;
            img.alt = 'Agent';
            img.style.cssText = 'width: 100%; height: 100%; object-fit: cover; border-radius: 50%;';
            avatarDiv.appendChild(img);
        } else {
            avatarDiv.innerHTML = '<i class="fas fa-robot"></i>';
        }
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.innerHTML = `
            <div class="loading-dots">
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
            </div>
        `;
        
        loadingDiv.appendChild(avatarDiv);
        loadingDiv.appendChild(contentDiv);
        
        chatMessages.appendChild(loadingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return loadingDiv;
    }

    // Function to remove loading indicator
    function removeLoading() {
        const loadingMessage = document.getElementById('loading-message');
        if (loadingMessage) {
            loadingMessage.remove();
        }
    }

    // Handle chat form submission
    if (chatForm) {
        chatForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const message = chatInput.value.trim();
            if (!message) return;
            
            // Disable input and button
            chatInput.disabled = true;
            chatSendBtn.disabled = true;
            
            // Add user message
            addMessage(message, true);
            
            // Clear input
            chatInput.value = '';
            
            // Show loading indicator
            showLoading();
            
            try {
                // Get CSRF token
                const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]')?.value || 
                                 getCookie('csrftoken');
                
                // Send message to server
                const response = await fetch('/api/chat/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrftoken
                    },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                
                // Remove loading indicator
                removeLoading();
                
                if (data.success) {
                    // Add bot response
                    addMessage(data.response, false);
                } else {
                    // Show error message
                    addMessage('Sorry, I encountered an error. Please try again.', false);
                }
            } catch (error) {
                // Remove loading indicator
                removeLoading();
                
                // Show error message
                addMessage('Sorry, I couldn\'t connect to the server. Please check your connection and try again.', false);
                console.error('Chat error:', error);
            } finally {
                // Re-enable input and button
                chatInput.disabled = false;
                chatSendBtn.disabled = false;
                chatInput.focus();
            }
        });
    }

    // Helper function to get CSRF token from cookies
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Close chat with Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && chatPanel && chatPanel.classList.contains('active')) {
            closeChat();
        }
    });

    // Social Feed - Like functionality
    // Use event delegation to handle dynamically loaded buttons
    let likeButtons = document.querySelectorAll('.btn-like');
    const likeModal = document.getElementById('likeModal');
    const likeForm = document.getElementById('likeForm');
    const likeNameInput = document.getElementById('likeName');
    let currentLikePostId = null;
    
    // Re-query buttons if they don't exist yet (for dynamic content)
    if (likeButtons.length === 0) {
        setTimeout(() => {
            likeButtons = document.querySelectorAll('.btn-like');
            initializeLikeButtons();
        }, 100);
    }
    
    // Like Modal functions
    function openLikeModal(postId) {
        currentLikePostId = postId;
        if (likeNameInput) likeNameInput.value = '';
        if (likeModal) {
            likeModal.style.display = 'flex';
            document.body.style.overflow = 'hidden';
            setTimeout(() => {
                if (likeNameInput) likeNameInput.focus();
            }, 100);
        }
    }
    
    function closeLikeModal() {
        if (likeModal) {
            likeModal.style.display = 'none';
            document.body.style.overflow = '';
        }
        currentLikePostId = null;
    }
    
    // Close like modal handlers
    if (document.getElementById('likeModalClose')) {
        document.getElementById('likeModalClose').addEventListener('click', closeLikeModal);
    }
    if (document.getElementById('likeModalCancel')) {
        document.getElementById('likeModalCancel').addEventListener('click', closeLikeModal);
    }
    if (likeModal) {
        const overlay = likeModal.querySelector('.modal-overlay');
        if (overlay) {
            overlay.addEventListener('click', closeLikeModal);
        }
    }
    
    // Like form submission
    if (likeForm) {
        likeForm.addEventListener('submit', function(e) {
            e.preventDefault();
            if (!currentLikePostId) return;
            
            const name = likeNameInput ? likeNameInput.value.trim() : '';
            if (!name) {
                alert('Please enter your name');
                return;
            }
            
            const button = document.querySelector(`.btn-like[data-post-id="${currentLikePostId}"]`);
            const icon = button?.querySelector('i');
            const likeCount = button?.querySelector('.like-count');
            
            fetch(`/api/posts/${currentLikePostId}/like/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({ name: name })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    if (data.liked && button) {
                        button.classList.add('liked');
                        if (icon) {
                            icon.classList.remove('far');
                            icon.classList.add('fas');
                        }
                    }
                    if (likeCount) {
                        likeCount.textContent = data.likes_count;
                    }
                    closeLikeModal();
                } else {
                    alert(data.error || 'Failed to like post. Please try again.');
                }
            })
            .catch(error => {
                console.error('Error liking post:', error);
                alert('Failed to like post. Please try again.');
            });
        });
    }
    
    function initializeLikeButtons() {
        likeButtons = document.querySelectorAll('.btn-like');
        likeButtons.forEach(button => {
            const postId = button.getAttribute('data-post-id');
            if (!postId) return;
            
            // Check if already liked on page load
            fetch(`/api/posts/${postId}/check-like/`)
                .then(response => response.json())
                .then(data => {
                    if (data.success && data.has_liked) {
                        button.classList.add('liked');
                        const icon = button.querySelector('i');
                        if (icon) {
                            icon.classList.remove('far');
                            icon.classList.add('fas');
                        }
                    }
                    const likeCount = button.querySelector('.like-count');
                    if (likeCount && data.likes_count !== undefined) {
                        likeCount.textContent = data.likes_count;
                    }
                })
                .catch(error => console.error('Error checking like:', error));
        });
    }
    
    // Use event delegation for like buttons
    document.addEventListener('click', function(e) {
        const likeButton = e.target.closest('.btn-like');
        if (likeButton) {
            e.preventDefault();
            e.stopPropagation();
            const postId = likeButton.getAttribute('data-post-id');
            if (!postId) return;
            
            const isLiked = likeButton.classList.contains('liked');
            
            // If already liked, just unlike (no need for name)
            if (isLiked) {
                if (confirm('Do you want to unlike this post?')) {
                    fetch(`/api/posts/${postId}/like/`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken')
                        },
                        body: JSON.stringify({ name: 'User' })
                    })
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            likeButton.classList.remove('liked');
                            const icon = likeButton.querySelector('i');
                            if (icon) {
                                icon.classList.remove('fas');
                                icon.classList.add('far');
                            }
                            const likeCount = likeButton.querySelector('.like-count');
                            if (likeCount) {
                                likeCount.textContent = data.likes_count;
                            }
                        }
                    })
                    .catch(error => {
                        console.error('Error unliking post:', error);
                        alert('Failed to unlike post. Please try again.');
                    });
                }
                return;
            }
            
            // Open like modal
            openLikeModal(postId);
        }
    });
    
    // Initialize like buttons
    initializeLikeButtons();

    // Social Feed - Comment functionality
    const commentModal = document.getElementById('commentModal');
    const commentModalForm = document.getElementById('commentModalForm');
    const commentNameInput = document.getElementById('commentName');
    const commentTextInput = document.getElementById('commentText');
    let currentCommentPostId = null;
    
    // Comment Modal functions
    function openCommentModal(postId) {
        currentCommentPostId = postId;
        commentNameInput.value = '';
        commentTextInput.value = '';
        commentModal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
        setTimeout(() => commentNameInput.focus(), 100);
    }
    
    function closeCommentModal() {
        commentModal.style.display = 'none';
        document.body.style.overflow = '';
        currentCommentPostId = null;
    }
    
    // Close comment modal handlers
    document.getElementById('commentModalClose')?.addEventListener('click', closeCommentModal);
    document.getElementById('commentModalCancel')?.addEventListener('click', closeCommentModal);
    commentModal?.querySelector('.modal-overlay')?.addEventListener('click', closeCommentModal);
    
    // Comment modal form submission
    commentModalForm?.addEventListener('submit', function(e) {
        e.preventDefault();
        if (!currentCommentPostId) return;
        
        const data = {
            name: commentNameInput.value.trim(),
            comment: commentTextInput.value.trim()
        };
        
        if (!data.name || !data.comment) {
            alert('Please fill in your name and comment');
            return;
        }
        
        const submitButton = commentModalForm.querySelector('button[type="submit"]');
        const originalText = submitButton.innerHTML;
        submitButton.disabled = true;
        submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i> Posting...';
        
        fetch(`/api/posts/${currentCommentPostId}/comment/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Add comment to list
                const commentsSection = document.getElementById(`comments-${currentCommentPostId}`);
                const commentsList = document.getElementById(`comments-list-${currentCommentPostId}`);
                
                // Show comments section if hidden
                if (commentsSection) {
                    commentsSection.style.display = 'block';
                }
                
                // Add new comment
                if (commentsList) {
                    const commentHtml = `
                        <div class="comment-item">
                            <div class="comment-author">
                                <strong>${data.comment.name}</strong>
                                <span class="comment-time">${data.comment.created_at}</span>
                            </div>
                            <div class="comment-text">${data.comment.comment}</div>
                        </div>
                    `;
                    commentsList.insertAdjacentHTML('beforeend', commentHtml);
                }
                
                // Update comment count
                const commentButton = document.querySelector(`.btn-comment-toggle[data-post-id="${currentCommentPostId}"]`);
                if (commentButton) {
                    const commentCount = commentButton.querySelector('.comment-count');
                    commentCount.textContent = parseInt(commentCount.textContent) + 1;
                }
                
                closeCommentModal();
                
                // Show and scroll to comments section
                showAllComments(currentCommentPostId);
            } else {
                alert(data.error || 'Failed to post comment. Please try again.');
            }
        })
        .catch(error => {
            console.error('Error posting comment:', error);
            alert('Failed to post comment. Please try again.');
        })
        .finally(() => {
            submitButton.disabled = false;
            submitButton.innerHTML = originalText;
        });
    });
    
    // Add click handler to show all comments
    function showAllComments(postId) {
        const commentsSection = document.getElementById(`comments-${postId}`);
        if (commentsSection) {
            commentsSection.style.display = 'block';
            commentsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }
    }
    
    // Global function to open comment modal from "Add Comment" button in comments section
    window.openCommentModalFromPost = function(postId) {
        openCommentModal(postId);
    };
    
    // Use event delegation for comment buttons
    document.addEventListener('click', function(e) {
        const commentButton = e.target.closest('.btn-comment-toggle');
        if (commentButton) {
            e.preventDefault();
            e.stopPropagation();
            const postId = commentButton.getAttribute('data-post-id');
            if (!postId) return;
            
            const commentsSection = document.getElementById(`comments-${postId}`);
            
            // If comments section is already visible, hide it
            if (commentsSection && commentsSection.style.display !== 'none') {
                commentsSection.style.display = 'none';
            } else {
                // Show all comments first, then open modal to add comment
                showAllComments(postId);
                // Small delay to show comments, then open modal
                setTimeout(() => {
                    openCommentModal(postId);
                }, 300);
            }
        }
    });

    // Social Feed - Comment form submission (for inline forms if they exist)
    const commentForms = document.querySelectorAll('.comment-form-inner');
    commentForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const postId = form.getAttribute('data-post-id');
            const formData = new FormData(form);
            const data = {
                name: formData.get('name'),
                email: formData.get('email'),
                comment: formData.get('comment')
            };
            
            const submitButton = form.querySelector('button[type="submit"]');
            const originalText = submitButton.innerHTML;
            submitButton.disabled = true;
            submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i> Posting...';
            
            fetch(`/api/posts/${postId}/comment/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Add comment to list
                    const commentsList = document.getElementById(`comments-list-${postId}`);
                    const commentHtml = `
                        <div class="comment-item">
                            <div class="comment-author">
                                <strong>${data.comment.name}</strong>
                                <span class="comment-time">${data.comment.created_at}</span>
                            </div>
                            <div class="comment-text">${data.comment.comment}</div>
                        </div>
                    `;
                    commentsList.insertAdjacentHTML('beforeend', commentHtml);
                    
                    // Update comment count
                    const commentButton = document.querySelector(`.btn-comment-toggle[data-post-id="${postId}"]`);
                    const commentCount = commentButton.querySelector('.comment-count');
                    commentCount.textContent = parseInt(commentCount.textContent) + 1;
                    
                    // Reset form
                    form.reset();
                    
                    // Scroll to new comment
                    commentsList.scrollTop = commentsList.scrollHeight;
                } else {
                    alert(data.error || 'Failed to post comment. Please try again.');
                }
            })
            .catch(error => {
                console.error('Error posting comment:', error);
                alert('Failed to post comment. Please try again.');
            })
            .finally(() => {
                submitButton.disabled = false;
                submitButton.innerHTML = originalText;
            });
        });
    });

    // Image Lightbox functionality
    const postImages = document.querySelectorAll('.post-image-clickable');
    const lightbox = document.getElementById('imageLightbox');
    const lightboxImage = document.getElementById('lightboxImage');
    const lightboxClose = document.getElementById('lightboxClose');
    const lightboxOverlay = document.querySelector('.lightbox-overlay');

    postImages.forEach(img => {
        img.addEventListener('click', function() {
            const imageUrl = this.getAttribute('data-image-url') || this.src;
            lightboxImage.src = imageUrl;
            lightbox.style.display = 'flex';
            document.body.style.overflow = 'hidden';
        });
    });

    function closeLightbox() {
        lightbox.style.display = 'none';
        document.body.style.overflow = '';
    }

    if (lightboxClose) {
        lightboxClose.addEventListener('click', closeLightbox);
    }

    if (lightboxOverlay) {
        lightboxOverlay.addEventListener('click', closeLightbox);
    }

    // Close lightbox with Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            if (lightbox && lightbox.style.display !== 'none') {
                closeLightbox();
            }
            if (likeModal && likeModal.style.display !== 'none') {
                closeLikeModal();
            }
            if (commentModal && commentModal.style.display !== 'none') {
                closeCommentModal();
            }
        }
    });
});

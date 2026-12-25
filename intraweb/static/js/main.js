// Intranet Portal Front-End Interactive Systems

document.addEventListener('DOMContentLoaded', () => {
    // 1. Theme Configuration
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIcon = themeToggleBtn ? themeToggleBtn.querySelector('i') : null;
    
    // Check local storage or system default
    const savedTheme = localStorage.getItem('intranet-theme');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    if (savedTheme === 'dark' || (!savedTheme && systemPrefersDark)) {
        document.documentElement.setAttribute('data-theme', 'dark');
        if (themeIcon) {
            themeIcon.className = 'fa-solid fa-sun';
        }
    } else {
        document.documentElement.setAttribute('data-theme', 'light');
        if (themeIcon) {
            themeIcon.className = 'fa-solid fa-moon';
        }
    }
    
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            let newTheme = 'light';
            
            if (currentTheme === 'light') {
                newTheme = 'dark';
                document.documentElement.setAttribute('data-theme', 'dark');
                if (themeIcon) themeIcon.className = 'fa-solid fa-sun';
            } else {
                document.documentElement.setAttribute('data-theme', 'light');
                if (themeIcon) themeIcon.className = 'fa-solid fa-moon';
            }
            
            localStorage.setItem('intranet-theme', newTheme);
        });
    }

    // 2. Responsive Sidebar Control
    const sidebarToggleBtn = document.getElementById('sidebar-toggle');
    const sidebarCloseBtn = document.getElementById('sidebar-close');
    const mobileQuickLinksTrigger = document.getElementById('mobile-quick-links-trigger');
    const sidebar = document.getElementById('sidebar');
    
    if (sidebarToggleBtn && sidebar) {
        sidebarToggleBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            sidebar.classList.add('show');
            document.body.classList.add('sidebar-open');
        });
    }

    if (sidebarCloseBtn && sidebar) {
        sidebarCloseBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            sidebar.classList.remove('show');
            document.body.classList.remove('sidebar-open');
        });
    }

    if (mobileQuickLinksTrigger && sidebar) {
        mobileQuickLinksTrigger.addEventListener('click', (e) => {
            e.stopPropagation();
            sidebar.classList.add('show');
            document.body.classList.add('sidebar-open');
        });
    }
    
    if (sidebar) {
        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (e) => {
            if (window.innerWidth < 992 && sidebar.classList.contains('show')) {
                const clickedToggle = sidebarToggleBtn && (sidebarToggleBtn === e.target || sidebarToggleBtn.contains(e.target));
                const clickedTrigger = mobileQuickLinksTrigger && (mobileQuickLinksTrigger === e.target || mobileQuickLinksTrigger.contains(e.target));
                if (!sidebar.contains(e.target) && !clickedToggle && !clickedTrigger) {
                    sidebar.classList.remove('show');
                    document.body.classList.remove('sidebar-open');
                }
            }
        });

        // Close sidebar when any quick link or View More/Back trigger is clicked
        const collapseTriggers = document.querySelectorAll('#sidebar a, .view-more-trigger, .back-to-grid-btn');
        collapseTriggers.forEach(trigger => {
            trigger.addEventListener('click', () => {
                if (window.innerWidth < 992) {
                    sidebar.classList.remove('show');
                    document.body.classList.remove('sidebar-open');
                }
            });
        });
    }

    // 3. Live Search Autocomplete Dropdown
    const searchInput = document.getElementById('global-search');
    const searchResultsDropdown = document.getElementById('search-results');
    
    if (searchInput && searchResultsDropdown) {
        let debounceTimer;
        
        searchInput.addEventListener('input', () => {
            clearTimeout(debounceTimer);
            const query = searchInput.value.trim();
            
            if (query.length < 2) {
                searchResultsDropdown.style.display = 'none';
                searchResultsDropdown.innerHTML = '';
                return;
            }
            
            debounceTimer = setTimeout(() => {
                fetch(`/api/search/?q=${encodeURIComponent(query)}`)
                    .then(response => response.json())
                    .then(data => {
                        const results = data.results;
                        searchResultsDropdown.innerHTML = '';
                        
                        if (results.length > 0) {
                            results.forEach(item => {
                                const a = document.createElement('a');
                                a.href = item.url;
                                a.className = 'search-result-item';
                                a.innerHTML = `
                                    <div class="d-flex justify-content-between align-items-center">
                                        <span class="fw-semibold text-truncate" style="max-width: 70%;">${item.title}</span>
                                        <span class="badge bg-secondary" style="font-size: 0.65rem;">${item.type}</span>
                                    </div>
                                    <div class="text-muted" style="font-size: 0.75rem; margin-top: 2px;">${item.subtext}</div>
                                `;
                                searchResultsDropdown.appendChild(a);
                            });
                            searchResultsDropdown.style.display = 'block';
                        } else {
                            searchResultsDropdown.innerHTML = `
                                <div class="p-3 text-muted text-center" style="font-size: 0.85rem;">
                                    No results match "${query}"
                                </div>
                            `;
                            searchResultsDropdown.style.display = 'block';
                        }
                    })
                    .catch(err => {
                        console.error('Error fetching search autocomplete:', err);
                    });
            }, 300); // 300ms debounce
        });
        
        // Hide dropdown when clicking outside
        document.addEventListener('click', (e) => {
            if (!searchInput.contains(e.target) && !searchResultsDropdown.contains(e.target)) {
                searchResultsDropdown.style.display = 'none';
            }
        });
        
        // Focus handler
        searchInput.addEventListener('focus', () => {
            if (searchInput.value.trim().length >= 2) {
                searchResultsDropdown.style.display = 'block';
            }
        });
    }

    // 4. Instant Document Tabs Filtering (Client-side fast search)
    const resourceTabLinks = document.querySelectorAll('.resource-tab');
    const resourceRows = document.querySelectorAll('.resource-row');
    
    if (resourceTabLinks.length > 0 && resourceRows.length > 0) {
        resourceTabLinks.forEach(tab => {
            tab.addEventListener('click', (e) => {
                e.preventDefault();
                
                // Toggle active class on tab buttons
                resourceTabLinks.forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                
                const selectedType = tab.getAttribute('data-type');
                
                resourceRows.forEach(row => {
                    const rowType = row.getAttribute('data-type');
                    if (selectedType === 'ALL' || rowType === selectedType) {
                        row.style.display = '';
                    } else {
                        row.style.display = 'none';
                    }
                });
            });
        });
    }

    // 5. In-table Client-Side Fast Query Filter
    const clientTableSearch = document.getElementById('table-search-input');
    if (clientTableSearch) {
        clientTableSearch.addEventListener('input', () => {
            const filter = clientTableSearch.value.toLowerCase().trim();
            const activeTab = document.querySelector('.resource-tab.active');
            const selectedType = activeTab ? activeTab.getAttribute('data-type') : 'ALL';
            
            resourceRows.forEach(row => {
                const titleText = row.querySelector('.resource-title') ? row.querySelector('.resource-title').textContent.toLowerCase() : '';
                const descText = row.querySelector('.resource-desc') ? row.querySelector('.resource-desc').textContent.toLowerCase() : '';
                const rowType = row.getAttribute('data-type');
                
                const matchesSearch = titleText.includes(filter) || descText.includes(filter);
                const matchesTab = selectedType === 'ALL' || rowType === selectedType;
                
                if (matchesSearch && matchesTab) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }

    // 6. Notifications Badge Read/Unread Status (localStorage tracking)
    const notificationsDropdown = document.getElementById('notificationsDropdown');
    const notificationsBadge = document.getElementById('notifications-badge');
    
    if (notificationsDropdown && notificationsBadge) {
        const latestNoticeId = notificationsDropdown.getAttribute('data-latest-id');
        const lastSeenNoticeId = localStorage.getItem('intranet-last-seen-notice');
        
        let unreadCount = 0;
        const notificationItems = document.querySelectorAll('.notification-item');
        
        // Loop through items to determine which are unread
        let seen = false;
        notificationItems.forEach(item => {
            const itemId = item.getAttribute('data-notification-id');
            if (lastSeenNoticeId && itemId === lastSeenNoticeId) {
                seen = true;
            }
            
            if (!seen) {
                unreadCount++;
                const itemBadge = item.querySelector('.dropdown-new-badge');
                if (itemBadge) {
                    itemBadge.style.display = 'inline-block';
                }
            }
        });
        
        // Show bell badge only if there are unread notifications
        if (unreadCount > 0) {
            notificationsBadge.textContent = unreadCount;
            notificationsBadge.style.display = 'inline-block';
        } else {
            notificationsBadge.style.display = 'none';
        }
        
        // Mark notices as read when the user opens the dropdown list
        notificationsDropdown.addEventListener('show.bs.dropdown', () => {
            if (latestNoticeId) {
                localStorage.setItem('intranet-last-seen-notice', latestNoticeId);
            }
            notificationsBadge.style.display = 'none';
        });
        
        // Hide individual item NEW badges when the dropdown is hidden (closed)
        notificationsDropdown.addEventListener('hidden.bs.dropdown', () => {
            document.querySelectorAll('.dropdown-new-badge').forEach(badge => {
                badge.style.display = 'none';
            });
        });
    }
});

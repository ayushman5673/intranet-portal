# Enterprise Intranet Portal

A modern, responsive, and feature-rich intranet communication and resource management platform built with Django. The portal serves as a central hub for corporate announcements, departmental document sharing, utility links management, and notifications.

---

## Key Features

### 1. Unified Bulletin Board (Announcements & Notices)
- **Direct Redirection**: Announcement titles and read actions dynamically redirect straight to attached PDF/Word documents (opening in a new tab) to bypass metadata page clicking.
- **Clean Preview Cards**: Notices with attachments hide verbose snippets, circular numbers, and expiry meta indicators to maintain a clean, readable dashboard grid layout.
- **Support for Rich Text Content**: Pinned announcements and category-specific bulletins support full description bodies.

### 2. Document & Resource Hub
- **Admin-Controlled 'NEW' Badges**: Newly uploaded files and folder directories show a prominent visual `NEW` badge on the dashboard. The badge auto-expires and vanishes based on an administrator-specified expiry date.
- **Folder Pages & Directories**: Organise files dynamically under parent pages (sub-resource folder layouts) that are expandable directly within the dashboard.
- **Dual Language Support**: Supports uploading main and secondary documents (e.g., in multiple languages or for different operating systems) side-by-side on a single item entry.
- **Active Document Filters**: Fast client-side document type filtering (Forms, Policies, Guidelines, Manuals) with responsive tables and instant table search.

### 3. Quick Links Navigation
- **Categorised Sidebar Links**: Enterprise Systems, Departmental Portals, and Utilities links rendered dynamically.
- **QuickLink Directory Folders**: Folder-type quick links redirect to dedicated, premium detail pages lists containing nested files, custom icons, publishing metadata, and client-side pagination.

### 4. Interactive Header Notification Tray
- **Merged Live Feed**: A combined real-time stream of the top 3 most recent notices and newly uploaded resources with active `NEW` badges, sorted chronologically with tie-breaker logic.
- **Client-Side Unread Tracking**: Bell icon badge showing unread count, computed dynamically using `localStorage` to identify unseen notifications.
- **Immediate Vanishing**: Badges on individual unread dropdown items fade immediately upon closing the dropdown, ensuring they don't persist once seen.

### 5. Premium Corporate Design
- **Theme Switcher**: Complete Dark Mode and Light Mode styling with unified theme persistence.
- **Responsive Layout**: Designed with HTML5 semantic tags, custom HSL/RGB palettes, subtle CSS transition micro-animations, and CSS glassmorphism.

---

## Technical Stack
- **Back-end Framework**: Python 3, Django 4.x / 5.x
- **Database**: SQLite (Development) / PostgreSQL / MySQL (Production)
- **Front-end Design**: HTML5, Vanilla CSS3 (Custom Variables), ES6 Vanilla JavaScript, Bootstrap 5.x
- **Icons**: FontAwesome 6 (CDN-based)

---

## Repository Structure

```
├── .gitignore              # Configured Git exclude patterns
├── README.md               # Project documentation
└── intraweb/               # Django project source root
    ├── manage.py           # Django command-line execution script
    ├── intraweb/           # Project configuration settings, routing, and WSGI
    ├── dashboard/          # Core views, context processors, and home layouts
    ├── notices/            # Bulletin announcement database models and details
    ├── resources/          # Resource category grid, model logic, and files
    ├── quicklinks/         # Navigation links and folder details directory
    ├── static/             # Global CSS and ES6 JavaScript modules
    └── templates/          # Base wrapper layout and HTML templates
```

---

## Installation & Local Setup

### 1. Clone the Repository and Navigate to the Directory
```bash
git clone <repository-url>
cd <repository-folder-name>
```

### 2. Set Up a Virtual Environment
Create and activate a Python virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install django pillow
```

### 4. Run Database Migrations
Apply the model schemas to the database:
```bash
python intraweb/manage.py migrate
```

### 5. Seed Demonstration Data
Seed the categories, notices, folders, and resources automatically:
```bash
python intraweb/manage.py seed_data
```

### 6. Run the Local Development Server
```bash
python intraweb/manage.py runserver
```
Once started, access the portal at [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

---

## Django Administration

The system exposes tabular inline forms to easily manage resources and directories.
- **Creating folders**: Create a `Resource` or `QuickLink` record and check the **Is Page/Folder** checkbox.
- **Nesting files**: Create a child file entry and select the appropriate folder in the **Parent** dropdown list.
- **Configuring 'NEW' Badge**: Set the **New Badge Expiry Date** field in the admin panel. The badge will disappear automatically once the local calendar date passes the configured date.
- **Accessing Panel**: Open `/admin/` on your browser and sign in using your superuser credentials.

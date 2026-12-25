from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.files.base import ContentFile
from datetime import date, timedelta
from dashboard.models import Notice, ResourceCategory, Resource, QuickLink


class Command(BaseCommand):
    help = "Seeds the database with generic demonstration data for the Intranet Portal"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database with sample intranet portal contents...")

        # 1. Clear existing data
        Notice.objects.all().delete()
        Resource.objects.all().delete()
        ResourceCategory.objects.all().delete()
        QuickLink.objects.all().delete()

        # 2. Create Resource Categories
        policies_cat = ResourceCategory.objects.create(name="Policies & Schemes")
        employment_cat = ResourceCategory.objects.create(name="Employment & Promotions")
        forms_cat = ResourceCategory.objects.create(name="Forms")
        rules_cat = ResourceCategory.objects.create(name="Rules & Circulars")
        guidelines_cat = ResourceCategory.objects.create(name="Guidelines")
        documents_cat = ResourceCategory.objects.create(name="Documents")
        downloads_cat = ResourceCategory.objects.create(name="Downloads")
        misc_cat = ResourceCategory.objects.create(name="Miscellaneous Information")
        ict_cat = ResourceCategory.objects.create(name="ICT Forms and Documents")
        holiday_cat = ResourceCategory.objects.create(name="Holiday")

        # 3. Create Quick Links
        QuickLink.objects.create(title="Intranet Portal Home", url="/", category="SYSTEMS", icon="fa-house", open_in_new_tab=False, order=1)
        QuickLink.objects.create(title="Employee Self-Service Portal", url="#", category="SYSTEMS", icon="fa-user", order=2)
        QuickLink.objects.create(title="Account & Access IDs", url="#", category="SYSTEMS", icon="fa-key", order=3)
        QuickLink.objects.create(title="ERP / HR Portal", url="#", category="SYSTEMS", icon="fa-desktop", order=4)
        QuickLink.objects.create(title="ERP User Manual", url="#", category="SYSTEMS", icon="fa-book-open", order=5)
        QuickLink.objects.create(title="Roles & Authorization Portal", url="#", category="SYSTEMS", icon="fa-shield-halved", order=6)
        QuickLink.objects.create(title="Company Website", url="https://example.com", category="SYSTEMS", icon="fa-earth-asia", order=7)
        QuickLink.objects.create(title="Activity Tracker Portal", url="#", category="SYSTEMS", icon="fa-clock-rotate-left", order=8)
        QuickLink.objects.create(title="Webmail Login", url="#", category="SYSTEMS", icon="fa-envelope", order=9)
        QuickLink.objects.create(title="Facility Booking System", url="#", category="SYSTEMS", icon="fa-users-gear", order=10)
        QuickLink.objects.create(title="Delegation of Authority", url="#", category="SYSTEMS", icon="fa-file-contract", order=11)
        QuickLink.objects.create(title="IT Helpdesk System", url="#", category="SYSTEMS", icon="fa-headset", order=12)
        QuickLink.objects.create(title="Quality Management System", url="#", category="SYSTEMS", icon="fa-network-wired", order=13)
        QuickLink.objects.create(title="Risk Management Policy", url="#", category="SYSTEMS", icon="fa-triangle-exclamation", order=14)
        QuickLink.objects.create(title="Document Workflow (eOffice)", url="#", category="SYSTEMS", icon="fa-file-invoice", order=15)

        directory_parent = QuickLink.objects.create(
            title="Phone Directory",
            description="Internal contact directory files for headquarters and regional branches",
            category="SYSTEMS",
            icon="fa-phone-volume",
            is_page=True,
            order=16
        )
        holiday_parent = QuickLink.objects.create(
            title="Holiday List",
            description="Annual holiday list files for headquarters and regional branches",
            category="SYSTEMS",
            icon="fa-calendar-days",
            is_page=True,
            order=17
        )

        # 4. Create Pinned Notice (featured bar) and sample recent notices
        today = date.today()
        Notice.objects.create(
            title="Annual Tax Statement (FY 2025-26) – All Offices",
            notice_no="REF/HQ/TAX-2026-01",
            category="CIRCULAR",
            content="Annual tax statements for the financial year 2025-26 have been published for Headquarters and all regional branches.",
            publish_date=today,
            is_pinned=True,
            file='notices/Mockup-document.pdf'
        )

        Notice.objects.create(
            title="Scheduled Network Maintenance Window Notice",
            notice_no="REF/HQ/IT/2026/05",
            category="NOTICE",
            content="Notice is hereby given that scheduled network maintenance will take place during the upcoming weekend window.",
            publish_date=today - timedelta(days=2),
            is_pinned=False,
            file='notices/Mockup-document.pdf'
        )

        Notice.objects.create(
            title="Updated Guidelines for Expense Reimbursement Processing",
            notice_no="REF/HQ/FIN-02",
            category="CIRCULAR",
            content="Updated instructions are issued to ensure smooth processing and timely settlement of employee reimbursement claims.",
            publish_date=today - timedelta(days=5),
            is_pinned=False,
            file='notices/Mockup-document.pdf'
        )

        # 5. Helper function to create resource documents
        today_date = timezone.now().date()

        def add_res(title, category, res_type="OTHER", order=0, publish_date=None, file_primary_label="English", file_secondary=None, file_secondary_label=None):
            Resource.objects.create(
                title=title,
                description=f"Sample reference file for {title}",
                resource_type=res_type,
                category=category,
                download_count=0,
                file_primary='resources/Mockup-document.pdf',
                file_primary_label=file_primary_label,
                file_secondary=file_secondary,
                file_secondary_label=file_secondary_label,
                publish_date=publish_date,
                order=order
            )

        # 6. Policies & Schemes
        policies = [
            "Corporate Management Policy",
            "Anti-Bribery & Compliance Policy",
            "Code of Business Conduct and Ethics",
            "Whistleblower Policy",
            "Enterprise Risk Management Plan",
            "Internal Operating Procedures",
            "Quality Certification License",
            "Vendor & Legal Engagement Policy",
        ]
        for p in policies:
            add_res(p, policies_cat, "POLICY", publish_date=today_date)

        # 7. Employment & Promotions
        employments = [
            "Annual Staff Directory & Grade List (2026)",
            "Office Order - Internal Transfer & Posting",
            "Internal Assessment - Provisional Results",
            "Departmental Assessment - Sample Paper",
        ]
        for e in employments:
            add_res(e, employment_cat, "OTHER", publish_date=today_date)

        # 8. Forms
        forms_with_dates = [
            ("Uniform & Equipment Reimbursement Form", today_date),
            ("Annual Tax Declaration Form (FY 2025-26)", today_date),
            ("Employee ID Card Request Form", None),  # Test N/A publish date
            ("Travel & Tour Approval Form", today_date),
            ("Parental Leave Application Form", None),  # Test N/A publish date
            ("Business Trip Expense Template (Word)", today_date),
            ("Official Travel Document Request Form", today_date),
        ]
        for f, d in forms_with_dates:
            add_res(f, forms_cat, "FORM", publish_date=d)

        # 9. Rules & Circulars
        rules = [
            "Scheduled System Maintenance Circular",
            "Updated Medical & Expense Processing Rules",
            "Post-Retirement Benefit Scheme Guidelines",
            "Benefit Scheme Amendment Notice",
            "Corporate Housing Allotment Rules",
            "General Administrative Circular",
        ]
        for r in rules:
            add_res(r, rules_cat, "POLICY", publish_date=today_date)

        # 10. Guidelines (as pages/directories containing documents)
        env_parent = Resource.objects.create(
            title="Environmental Compliance Guidelines",
            description="Guidelines and documentation for environmental compliance reviews",
            resource_type="GUIDELINE",
            category=guidelines_cat,
            is_page=True,
            publish_date=today_date
        )
        Resource.objects.create(
            title="Compliance Framework Overview",
            description="Reference overview defining compliance requirements",
            resource_type="GUIDELINE",
            category=guidelines_cat,
            parent=env_parent,
            file_primary='resources/Mockup-document.pdf',
            publish_date=today_date
        )
        Resource.objects.create(
            title="Project Assessment Application Form",
            description="Application format for obtaining internal compliance approval",
            resource_type="GUIDELINE",
            category=guidelines_cat,
            parent=env_parent,
            file_primary='resources/Mockup-document.pdf',
            publish_date=today_date
        )

        estimation_parent = Resource.objects.create(
            title="Standard Project Estimation Procedure",
            description="Standard procedural guidelines for project planning and estimation",
            resource_type="GUIDELINE",
            category=guidelines_cat,
            is_page=True,
            publish_date=today_date
        )
        Resource.objects.create(
            title="Project Estimation Standard Operating Procedure",
            description="Standard operating procedure document",
            resource_type="GUIDELINE",
            category=guidelines_cat,
            parent=estimation_parent,
            file_primary='resources/Mockup-document.pdf',
            publish_date=today_date
        )

        ims_parent = Resource.objects.create(
            title="Integrated Management System Guidelines",
            description="IMS implementation manuals and audit checklists",
            resource_type="GUIDELINE",
            category=guidelines_cat,
            is_page=True,
            publish_date=today_date
        )
        Resource.objects.create(
            title="IMS Implementation Manual (QMS/EMS/OHS)",
            description="Complete procedural manual",
            resource_type="GUIDELINE",
            category=guidelines_cat,
            parent=ims_parent,
            file_primary='resources/Mockup-document.pdf',
            publish_date=today_date
        )

        # 11. Documents
        docs = [
            "List of Approved Medical Providers",
            "Public Records Retention Policy",
            "Information Access Guidelines",
        ]
        for d in docs:
            add_res(d, documents_cat, "OTHER", publish_date=today_date)

        # 12. Downloads (excluding dual-OS VPN client from regular loop)
        downloads = [
            "Corporate Letterhead Template (2026)",
            "Brand Fonts Package",
            "Official Memo Template",
            "Standard Report Template",
            "Language Pack Installer",
            "Regional Keyboard Setup Guide",
            "Typography Utility Pack",
            "Approved Desktop Software",
        ]
        for d in downloads:
            add_res(d, downloads_cat, "OTHER", publish_date=today_date)

        # Seed VPN client with Windows & Mac files
        Resource.objects.create(
            title="VPN Client (WIN/MAC)",
            description="VPN client installers for Windows and macOS",
            resource_type="OTHER",
            category=downloads_cat,
            file_primary='resources/Mockup-document.pdf',
            file_primary_label="Windows",
            file_secondary='resources/Mockup-document.pdf',
            file_secondary_label="Mac",
            download_count=0,
            publish_date=today_date,
            order=0
        )

        # 13. Miscellaneous Information
        miscs = [
            "Cybersecurity Awareness Quiz - Winners List",
            "Annual Employee Merit Scholarship (2025-26)",
            "Scholarship Program Guidelines",
            "Medical Referral Assistance Procedure",
            "Software Installation Quick Guide",
        ]
        for m in miscs:
            add_res(m, misc_cat, "OTHER", publish_date=today_date)

        # 14. ICT Forms and Documents
        icts = [
            "Corporate Email Registration Form (Excel)",
            "New ERP User ID Request Form",
            "Access Provisioning / Removal Form",
            "VPN & Remote Access Usage Policy",
            "Internet Access Form (Full-Time Employees)",
            "Internet Access Form (Contractors & Interns)",
            "Internet Access Form (External Vendors)",
            "Guest Wi-Fi Access Request Form",
            "VPN Access Registration Form",
        ]
        for i in icts:
            add_res(i, ict_cat, "FORM", publish_date=today_date)

        # 15. Seed Holiday lists (ordered) as sub-links under the Holiday List parent page
        mock_file_content = b"%PDF-1.4 Sample PDF Content"

        hq_holiday = QuickLink.objects.create(
            title="Headquarters",
            description="Headquarters Holiday List",
            parent=holiday_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=1
        )
        hq_holiday.document.save('HQ_Holiday_List.pdf', ContentFile(mock_file_content), save=True)

        region_a_holiday = QuickLink.objects.create(
            title="Region A",
            description="Region A Holiday List",
            parent=holiday_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=2
        )
        region_a_holiday.document.save('Region_A_Holiday_List.pdf', ContentFile(mock_file_content), save=True)

        region_b_holiday = QuickLink.objects.create(
            title="Region B",
            description="Region B Holiday List",
            parent=holiday_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=3
        )
        region_b_holiday.document.save('Region_B_Holiday_List.pdf', ContentFile(mock_file_content), save=True)

        region_c_holiday = QuickLink.objects.create(
            title="Region C",
            description="Region C Holiday List",
            parent=holiday_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=4
        )
        region_c_holiday.document.save('Region_C_Holiday_List.pdf', ContentFile(mock_file_content), save=True)

        # 16. Seed Phone Directory lists (ordered) as sub-links under Phone Directory parent page
        hq_dir = QuickLink.objects.create(
            title="HQ Phone Directory",
            description="Headquarters internal telephone extension directory",
            parent=directory_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=1
        )
        hq_dir.document.save('HQ_Phone_Directory.pdf', ContentFile(mock_file_content), save=True)

        region_a_dir = QuickLink.objects.create(
            title="Region A Directory",
            description="Branch Office Region A telephone directory",
            parent=directory_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=2
        )
        region_a_dir.document.save('Region_A_Directory.pdf', ContentFile(mock_file_content), save=True)

        region_b_dir = QuickLink.objects.create(
            title="Region B Directory",
            description="Branch Office Region B telephone directory",
            parent=directory_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=3
        )
        region_b_dir.document.save('Region_B_Directory.pdf', ContentFile(mock_file_content), save=True)

        region_c_dir = QuickLink.objects.create(
            title="Region C Directory",
            description="Branch Office Region C telephone directory",
            parent=directory_parent,
            category="SYSTEMS",
            publish_date=today_date,
            order=4
        )
        region_c_dir.document.save('Region_C_Directory.pdf', ContentFile(mock_file_content), save=True)

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))

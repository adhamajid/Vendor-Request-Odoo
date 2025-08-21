{
    'name': 'Vendor Registration Request',
    'version': '18.0.1.0.0',
    'category': 'Purchase',
    'summary': 'Vendor Registration Request Management System',
    'description': """
        This module allows vendors to submit registration requests through a web form.
        Administrators can approve or reject these requests and automatically create vendor records.
    """,
    'author': 'Abajoo',
    'website': 'https://www.abajoo.com',
    'depends': ['base', 'purchase', 'website', 'mail', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
        'data/email_templates.xml',
        'views/vendor_request_views.xml',
        'views/website_vendor_request_templates.xml',
        'views/menu_items.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}

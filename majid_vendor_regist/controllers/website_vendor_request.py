from odoo import http
from odoo.http import request
import base64

class WebsiteVendorRequest(http.Controller):
    
    @http.route('/vendor-request', type='http', auth='user', website=True)
    def vendor_request_form(self, **kwargs):
        """Display vendor registration form"""
        return request.render('majid_vendor_regist.vendor_request_form_template')
    
    @http.route('/vendor-request/submit', type='http', auth='user', website=True, methods=['POST'], csrf=False)
    def vendor_request_submit(self, **post):
        """Submit vendor registration request"""
        try:
            # Handle file upload
            profile_photo = None
            profile_photo_name = None
            if post.get('profile_photo'):
                file_data = post['profile_photo']
                if hasattr(file_data, 'read'):
                    profile_photo = base64.b64encode(file_data.read())
                    profile_photo_name = getattr(file_data, 'filename', 'profile.png')
            
            # Create vendor request
            vendor_request = request.env['vendor.request'].sudo().create({
                'name': post.get('name'),
                'vendor_type': post.get('vendor_type', 'company'),
                'email': post.get('email'),
                'phone': post.get('phone'),
                'mobile': post.get('mobile'),
                'address': post.get('address'),
                'zip_code': post.get('zip_code'),
                'npwp': post.get('npwp'),
                'state': 'draft',
                'website_link': post.get('website_link'),
                'profile_photo': profile_photo,
                'profile_photo_name': profile_photo_name,
            })
            
            # Create contact persons
            contact_names = post.getlist('contact_name')
            contact_emails = post.getlist('contact_email')
            contact_phones = post.getlist('contact_phone')
            
            for i in range(len(contact_names)):
                if contact_names[i] and contact_emails[i]:
                    request.env['vendor.request.contact'].sudo().create({
                        'request_id': vendor_request.id,
                        'name': contact_names[i],
                        'email': contact_emails[i],
                        'phone': contact_phones[i] if i < len(contact_phones) else '',
                    })
            
            return request.render('majid_vendor_regist.vendor_request_thank_you_template')
            
        except Exception as e:
            return request.render('majid_vendor_regist.vendor_request_form_template', {
                'error_message': 'An error occurred while submitting your request. Please try again.'
            })

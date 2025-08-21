from odoo import models, fields, api
from odoo.exceptions import UserError

class VendorRequest(models.Model):
    _name = 'vendor.request'
    _description = 'Vendor Registration Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char('Name', required=True, tracking=True)
    vendor_type = fields.Selection([
        ('individual', 'Individual'),
        ('company', 'Company')
    ], string='Vendor Type', default='company', required=True)
    
    # Contact Information
    email = fields.Char('Email', required=True)
    phone = fields.Char('Phone')
    mobile = fields.Char('Mobile')
    
    # Address Information
    address = fields.Char('Address')
    zip_code = fields.Char('Zip/Postal Code')
    website_link = fields.Char('Website Link')
    npwp = fields.Char(
        string='NPWP', 
        required=True,
        track_visibility='onchange',
        help='Nomor Pokok Wajib Pajak'
    )
    
    # Profile Photo
    profile_photo = fields.Binary('Profile Photo')
    profile_photo_name = fields.Char('Profile Photo Name')
    
    # Contact Persons
    contact_ids = fields.One2many('vendor.request.contact', 'request_id', string='Contacts')
    
    # Status
    state = fields.Selection([
        ('draft', 'To Approve'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', default='draft', tracking=True)
    
    reject_reason = fields.Text('Reject Reason')
    
    # Related Vendor
    vendor_id = fields.Many2one('res.partner', string='Created Vendor', readonly=True)
    
    def action_approve(self):
        """Approve the vendor request and create vendor record"""
        for record in self:
            if record.state != 'draft':
                raise UserError('Only draft requests can be approved.')
            
            # Create vendor record
            vendor_vals = {
                'name': record.name,
                'is_company': record.vendor_type == 'company',
                'supplier_rank': 1,
                'email': record.email,
                'phone': record.phone,
                'mobile': record.mobile,
                'street': record.address,
                'zip': record.zip_code,
                'website': record.website_link,
                'vat': record.npwp,
                'image_1920': record.profile_photo,
            }
            
            vendor = self.env['res.partner'].create(vendor_vals)
            
            # Create contact persons
            for contact in record.contact_ids:
                contact_vals = {
                    'name': contact.name,
                    'email': contact.email,
                    'phone': contact.phone,
                    'parent_id': vendor.id,
                    'type': 'contact',
                    'is_company': False,
                }
                self.env['res.partner'].create(contact_vals)
            
            record.write({
                'state': 'approved',
                'vendor_id': vendor.id
            })
            
            # Send approval email
            record._send_approval_email()
    
    def action_reject(self):
        """Open wizard to reject with reason"""
        return {
            'name': 'Reject Vendor Request',
            'type': 'ir.actions.act_window',
            'res_model': 'vendor.request.reject.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_request_id': self.id}
        }
    
    def _send_approval_email(self):
        """Send approval email to vendor"""
        template = self.env.ref('majid_vendor_regist.email_template_vendor_approved')
        if template:
            template.send_mail(self.id, force_send=True)
    
    def _send_rejection_email(self):
        """Send rejection email to vendor"""
        template = self.env.ref('majid_vendor_regist.email_template_vendor_rejected')
        if template:
            template.send_mail(self.id, force_send=True)


class VendorRequestContact(models.Model):
    _name = 'vendor.request.contact'
    _description = 'Vendor Request Contact Person'
    
    request_id = fields.Many2one('vendor.request', string='Request', ondelete='cascade')
    name = fields.Char('Name', required=True)
    email = fields.Char('Email', required=True)
    phone = fields.Char('Phone')

    def create(self, vals):
        """Override create to send notification emails"""
        result = super(VendorRequest, self).create(vals)
        
        # Send notification to administrators if configured
        notification_emails = self.env['ir.config_parameter'].sudo().get_param(
            'majid_vendor_regist.notification_emails', ''
        )
        
        if notification_emails:
            emails = [email.strip() for email in notification_emails.split(',') if email.strip()]
            if emails:
                template = self.env.ref('majid_vendor_regist.email_template_new_request_notification', raise_if_not_found=False)
                if template:
                    for email in emails:
                        template.with_context(email_to=email).send_mail(result.id, force_send=True)
        
        # Auto-approve if configured
        auto_approve = self.env['ir.config_parameter'].sudo().get_param(
            'majid_vendor_regist.auto_approve_requests', False
        )
        
        if auto_approve:
            result.action_approve()
        
        return result

    @api.model
    def get_vendor_request_stats(self):
        """Get statistics for dashboard"""
        return {
            'total_requests': self.search_count([]),
            'pending_requests': self.search_count([('state', '=', 'draft')]),
            'approved_requests': self.search_count([('state', '=', 'approved')]),
            'rejected_requests': self.search_count([('state', '=', 'rejected')]),
        }
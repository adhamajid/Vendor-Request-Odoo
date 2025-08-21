from odoo import models, fields, api

class VendorRequestRejectWizard(models.TransientModel):
    _name = 'vendor.request.reject.wizard'
    _description = 'Vendor Request Reject Wizard'
    
    request_id = fields.Many2one('vendor.request', string='Request')
    reject_reason = fields.Text('Reject Reason', required=True, 
                               default='Not Under Criteria for Creation of Vendor')
    
    def action_confirm_reject(self):
        """Confirm rejection with reason"""
        if self.request_id:
            # Get contact info from vendor request
            contact_email = self.request_id.email  # Assuming email field exists
            contact_name = self.request_id.name    # Assuming name field exists
            
            # Update request state and reason
            self.request_id.write({
                'state': 'rejected',
                'reject_reason': self.reject_reason
            })
            
            # Send rejection email
            template = self.env.ref('majid_vendor_regist.email_template_vendor_rejected')

            if template:
                template.with_context(
                    email_to=contact_email,
                    contact_name=contact_name,
                ).send_mail(self.request_id.id, force_send=True)
                
        return {'type': 'ir.actions.act_window_close'}
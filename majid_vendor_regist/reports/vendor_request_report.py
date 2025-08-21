from odoo import models, fields, tools

class VendorRequestReport(models.Model):
    _name = 'vendor.request.report'
    _description = 'Vendor Request Analysis'
    _auto = False

    name = fields.Char('Vendor Name', readonly=True)
    vendor_type = fields.Selection([
        ('individual', 'Individual'),
        ('company', 'Company')
    ], string='Vendor Type', readonly=True)
    state = fields.Selection([
        ('draft', 'To Approve'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', readonly=True, default='draft')
    request_date = fields.Date('Request Date', readonly=True)
    approval_date = fields.Date('Approval Date', readonly=True)
    days_to_approve = fields.Integer('Days to Approve', readonly=True)
    contact_count = fields.Integer('Number of Contacts', readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    vr.id,
                    vr.name,
                    vr.vendor_type,
                    vr.create_date::date as request_date,
                    CASE 
                        WHEN vr.state = 'approved' THEN vr.write_date::date
                        ELSE NULL
                    END as approval_date,
                    CASE 
                        WHEN vr.state = 'approved' THEN 
                            DATE_PART('day', vr.write_date::timestamp - vr.create_date::timestamp)::integer
                        ELSE NULL
                    END as days_to_approve,
                    (SELECT COUNT(*) FROM vendor_request_contact vrc WHERE vrc.request_id = vr.id) as contact_count
                FROM vendor_request vr
            )
        """ % self._table)
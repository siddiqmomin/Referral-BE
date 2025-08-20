from odoo import models, fields, api
from odoo.exceptions import ValidationError
import logging
from odoo.http import request
_logger = logging.getLogger(__name__)

class ResUserImagePartner(models.Model):
    _name = 'res.image'
    _description = 'User Image'

    image = fields.Binary(string="Image")
    user_id = fields.Many2one('res.users', string='user')
    
    
class traget(models.Model):
    _name = 'service.service.target'
    _description = 'Service Target'

    
    service_name = fields.Many2one('service.service' ,string='user')
    target = fields.Float(string="Target")
    
class ResUsers(models.Model):
    _inherit = 'res.users'
    _description = 'table for store users credentials'

    otp = fields.Char(string="Signup OTP", help="Stores OTP for signup verification")
    user_doc_ids = fields.One2many('res.users.docs', 'user_id', string='User Doc')
    user_image = fields.One2many('res.image', 'user_id', string='User Image')
    user_escalation = fields.One2many('ref.escalation', 'user_id', string='User Image')
    token = fields.Char(string="Token", help="Stores the token for session management")
    image = fields.Binary(string="Image")
    role = fields.Selection(
        [
            ('agent', 'Agent'),
            ('coordinate', 'Co-ordinate'),
            ('referral_partner', 'Referral Partner'),
            ('admin', 'Admin')
        ],
        string='Role'
    )
    service_type = fields.Many2many('service.service', string="Service Type")
    busines_name = fields.Char(string="Business Name")
    busines_type = fields.Char(string="Business Type")
    statement_ids = fields.One2many('ref.statement', 'user_id', string='User Doc')
    dashboard_box = fields.Json('Dashboard Box')
    dashboard_graph = fields.Json('Dashboard Graph')
    total_withdraw = fields.Float('Total Withdraw', default=0)
    total_pending = fields.Float('Total pending', default=0)
    total_commission = fields.Float('Total Commission', default=0)
    other_bussiness =fields.Char('Other Bussiness')
    term_condition = fields.Boolean('Term Condition', default=False)
    bank_name= fields.Char('Bank Name')
    account_name= fields.Char('Account Name')
    iban= fields.Char('IBAN')
    ifsc_code=fields.Char('IFSC Code')
    
    swift_bic_code= fields.Char('SWIFC/BIC Code')
    account_type=fields.Selection(
        [
            ('checking', 'Checking'),
            ('savings', 'Savings'),
            ('other', 'Other')
        ],
        string='Account Type'
    )
    account_holder_name= fields.Char('Account Holder Name')
    working = fields.Boolean('Working',default = True)
    my_coordinate = fields.Many2one("res.users",string="My Coordinate")
    res_users_docs_kyc = fields.One2many('res.users.docs.kyc', 'user_id', string="KYC Documents")


    def write(self,vals):
        res = super(ResUsers, self).write(vals)
        for record in self:
            if 'my_coordinate' in vals:
                doc_check = record.user_doc_ids.mapped('is_validated')
                if len(doc_check) == 0 or False not in doc_check:
                    template_validated = request.env.ref("Referral-Odoo.email_template_verify_doc")
                    smtp_server = request.env['ir.mail_server'].sudo().search([], limit=1)

                    if template_validated and smtp_server:
                        email_values = {
                            'email_cc': False,
                            'auto_delete': False,
                            'message_type': 'user_notification',
                            'recipient_ids': [],
                            'partner_ids': [],
                            'scheduled_date': False,
                            'email_from': smtp_server.smtp_user,
                            'email_to': record.login
                        }
                        status = template_validated.sudo().send_mail(record.id, force_send=True, email_values=email_values)





class MailMessage(models.Model):
    _inherit = 'mail.message'
    
    is_read = fields.Boolean('Is Read',default = True)

class BankStatement(models.Model):
    _name = "ref.statement"
    _description = 'table for docs verification'

    user_id = fields.Many2one('res.users', string='user')
    lead_id = fields.Many2one('crm.lead', string='lead')
    commission = fields.Float(string="commission")
    lead_name = fields.Char("Lead Name")
    service_name = fields.Char("Service Name")

class Escalation(models.Model):
    _name = "ref.escalation"
    _description = 'coordinate Escalation'

    user_id = fields.Many2one('res.users', string='user')
    lead_id = fields.Many2one('crm.lead', string='lead')
    number = fields.Integer("Escalation number",default =0)
    message = fields.Char("Escalation Message")
    # service_name = fields.Char("Service Name")

class ResUsersDocs(models.Model):
    _name = "res.users.docs"
    _description = 'table for docs verification'

    user_id = fields.Many2one('res.users', string='user')
    doc_name = fields.Char('Doc Name')
    is_validated = fields.Boolean('Is Validated',default = False)
 
    reasons = fields.Text(' Reject Reasons')
    document = fields.Binary('document')
    
    is_rejected = fields.Boolean('Rejected',default = False)
    is_validated = fields.Boolean('Is Validated',default = False) 
    display_validity = fields.Char(string="Validity", compute="_compute_display_validity")

    @api.depends('is_validated')
    def _compute_display_validity(self):
        for record in self:
            record.display_validity = 'Validated' if record.is_validated else 'Not Validated'

    # @api.onchange('is_validated')
    # def _onchange_is_validated(self):
    #     if self.is_validated:
    #         _logger.info(f"User ID: {self.user_id.id}, User Name: {self.user_id.name}, User Email: {self.user_id.login}")
    #         self.send_validation_email(self.user_id)
    # @api.onchange('is_rejected')
    def write(self,vals):
        res = super(ResUsersDocs, self).write(vals)
        for record in self:
            if record.is_rejected:
                _logger.info(f"User ID: {self.user_id.id}, User Name: {self.user_id.name}, User Email: {self.user_id.login}")
                self.send_rejection_email(self.user_id)

    # def send_validation_email(self, user):
    #     if not user.login:
    #         _logger.warning(f"Cannot send email, no email address set for user: {user.name}")
    #         return

    #     template_validated = self.env.ref("Referral-Odoo.email_template_verify_doc")
    #     smtp_server = self.env['ir.mail_server'].sudo().search([], limit=1)

    #     if template_validated and smtp_server:
    #         email_values = {
    #             'email_cc': False,
    #             'auto_delete': False,
    #             'message_type': 'user_notification',
    #             'recipient_ids': [],
    #             'partner_ids': [],
    #             'scheduled_date': False,
    #             'email_from': smtp_server.smtp_user,
    #             'email_to': user.login  # Ensure this is the user's email
    #         }
    #         template_validated.sudo().send_mail(user.id, force_send=True, email_values=email_values)
    #         _logger.info(f"Validation email sent to {user.login}")
    #     else:
    #         _logger.warning("Unable to send validation email. Check template, SMTP server, and user email.")
    def send_rejection_email(self, user):
        if not user.login:
            _logger.warning(f"Cannot send email, no email address set for user: {user.name}")
            return

        template_rejected = self.env.ref("Referral-Odoo.email_ref_document_rejection")
        smtp_server = self.env['ir.mail_server'].sudo().search([], limit=1)

        if template_rejected and smtp_server:
            email_values = {
                'email_cc': False,
                'auto_delete': False,
                'message_type': 'user_notification',
                'recipient_ids': [],
                'partner_ids': [],
                'scheduled_date': False,
                'email_from': smtp_server.smtp_user,
                'email_to': user.login  # Ensure this is the user's email
            }
            template_rejected.sudo().send_mail(self.id, force_send=True, email_values=email_values)
            _logger.info(f"Rejection email sent to {user.login}")
        else:
            _logger.warning("Unable to send rejection email. Check template, SMTP server, and user email.")



class Signdata(models.Model):
    _name = 'ref.sign.data'
    _description = 'data'
    _rec_name ='heading'
    
    title = fields.Char(required=True) 
    heading=fields.Char(string="Heading",)
    slogan=fields.Char(string="Slogan")
    description=fields.Text(string="Description")
    back_image=fields.Binary(string="Image")

    # @api.model
    # def create(self, vals):
    #     if self.search([]):
    #         raise ValidationError("You can only create one record of this model.")
    #     return super(Signdata, self).create(vals)

    # def write(self, vals):
    #     if len(self) > 1:
    #         raise ValidationError("You can only have one record of this model.")
    #     return super(Signdata, self).write(vals)

    # @api.model
    # def _check_unique_record(self):
    #     if self.search_count([]) > 1:
    #         raise ValidationError("You can only have one record of this model.")

    # @api.model
    # def init(self):
    #     self._check_unique_record()




class ResUsersKYC(models.Model):
    _name = "res.users.docs.kyc"
    _description = 'table for kyc verification'

    user_id = fields.Many2one('res.users', string='user')
    doc_name = fields.Char('Doc Name')
    document = fields.Binary('document')
    
    
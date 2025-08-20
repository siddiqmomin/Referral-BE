import logging
from odoo import models, api, _

class CRMLead(models.Model):
    _inherit = 'crm.lead'

    _logger = logging.getLogger(__name__)

    @api.model
    def write(self, vals):
        won_stage = self.env['crm.stage'].search([('is_won', '=', True)], limit=1)
        old_stage_id = self.stage_id.id

        result = super(CRMLead, self).write(vals)

        new_stage_id = vals.get('stage_id')
        if new_stage_id and new_stage_id == won_stage.id and old_stage_id != won_stage.id:
            self.send_won_email()

        return result

    def send_won_email(self):
        template = self.env.ref("Referral-Odoo.email_template_referral_won")
        smtp_server = self.env['ir.mail_server'].sudo().search([], limit=1)

        if template:
            for lead in self:
                user = lead.user_id
                if user:
                    try:
                        self._logger.info(f"Attempting to send email for lead ID: {lead.id} to user ID: {user.id} with email: {user.email}")

                        # Prepare email values
                        email_values = {
                            'email_cc': False,
                            'auto_delete': False,
                            'message_type': 'notification',
                            'recipient_ids': [],
                            'partner_ids': [],
                            'scheduled_date': False,
                            'email_from': smtp_server.smtp_user,
                            'email_to': user.email
                        }

                        # Send the email
                        template.sudo().send_mail(user.id, email_values=email_values, force_send=True)

                        # Log success

                    except Exception as e:
                        self._logger.error(f"Failed to send email for lead ID: {lead.id} to user ID: {user.id}. Error: {e}")

                else:
                    self._logger.error(f"No user associated with lead ID: {lead.id}. Cannot send email.")
        else:
            self._logger.error("Email template not found. Please check the external ID.")







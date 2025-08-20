from odoo import http
from odoo.http import request
import random
import string




class PasswordResetController(http.Controller):

    def generate_token(self):
        """Generate a random token."""
        token = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
        return token

    @http.route('/api/ref/reset_password', auth="public",methods=['POST'], type="json", cors="*")
    def user_reset_password(self, email=None):
        try:
            if not email :
                return {"success": False, "message": "Invalid request data"}

            user_instance = request.env['res.users'].sudo().search([
                ('login', '=', email),('active', 'in', [True, False])
            ], limit=1)

            if not user_instance:
                return {"success": False, "message": "User does not exist. Please sign up first."}

            token = self.generate_token()

            user_instance.sudo().write({"active":True,"token":token})

            template = request.env.ref("Referral-Odoo.email_template_verify_token")

            smtp_server = request.env['ir.mail_server'].sudo().search([])

            if not smtp_server:
                return {"success": False, "message": "SMTP server not configured"}

            if not smtp_server.smtp_user:
                return {"success": False, "message": "SMTP username not configured"}

            email_values = {
                'email_cc': False,
                'auto_delete': False,
                'message_type': 'user_notification',
                'recipient_ids': [],
                'partner_ids': [],
                'scheduled_date': False,
                'email_from': smtp_server.smtp_user,
                'email_to': email,
            }

            if email and template:
                referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
                comapany_id = int(referral_comapany_id)
                company = request.env['res.company'].sudo().search([('id','=',comapany_id)], limit=1)
                web_link = company.website
                status = template.sudo().with_context(web_link=web_link).send_mail(user_instance.id, force_send=True, email_values=email_values)

                return {"success": True, "message": "OTP email sent", "token":token}

            else:
                return {"success": False, "message": "Something went wrong"}

        except Exception as e:
            return {"success": False, "message": str(e)}



    @http.route('/api/ref/update_password', type='json', auth="public", methods=['POST'], cors="*")
    def update_password(self, new_password, confirm_password, token):
        if new_password != confirm_password:
            return {"success": False, "message": "New password and confirm password do not match"}
        
        try:
            user = request.env['res.users'].sudo().search([ ('token', '=', token)], limit=1)
            if user:
                user.sudo().write({'password': new_password, 'token': False})
                return {"success": True, "message": "Password updated successfully"}
            else:
                return {"success": False, "message": "Invalid token"}
        
        except Exception as e:
            return {"success": False, "message": str(e)}
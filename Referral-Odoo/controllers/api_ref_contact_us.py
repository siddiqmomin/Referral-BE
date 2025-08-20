from odoo import http
from odoo.http import request
from odoo import http
from odoo.http import request
import logging
_logger = logging.getLogger(__name__)
class ContactForm(http.Controller):
   
    @http.route('/ref/api/contactus/page/', auth="public", type="json", cors="*")
    def get_contact_us_info(self, language='en_US'):
        try:
            contact_us_instance = request.env.ref('Referral-Odoo.default_contact_us_record').sudo()
            return {
                "title": contact_us_instance.title , 
                "description": contact_us_instance.description ,
                "banner": f"/web/image?model=reference.contactus.record&id={contact_us_instance.id}&field=banner" if contact_us_instance.banner else ""  ,
                "form_image": f"/web/image?model=reference.contactus.record&id={contact_us_instance.id}&field=form_image" if contact_us_instance.form_image else ""  ,
                "banner_image_mobile":f"/web/image?model=reference.contactus.record&id={contact_us_instance.id}&field=banner_image_mobile" if contact_us_instance.banner_image_mobile else ""  ,
                "banner_alternate_text": contact_us_instance.banner_alternate_text ,
                "location_url": contact_us_instance.location_url ,
                "location": contact_us_instance.location ,
                "phone": contact_us_instance.phone ,
                "email": contact_us_instance.email ,
                "open_close_hour": contact_us_instance.open_close_hour ,
                "sub_heading" : contact_us_instance.sub_heading ,
                "sub_heading_description": contact_us_instance.sub_heading_description ,
            }
        except Exception as e:
            return {"error": str(e)}
   
   
 
    @http.route('/ref/api/contactform/post/', auth="public", type="json", cors="*")
    def record_contact_form_response(self, name=None, last_name=None, country_code=None, phone=None, email=None, message=None):
        try:
            if not all([name, email]):
                return {"success": False, "message": "Invalid request data: Name and Email are required"}

            email = email.strip()
            referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
            comapany_id = int(referral_comapany_id)
            company = request.env['res.company'].sudo().browse(comapany_id)

            contact_form_instance = request.env["reference.contactus"].sudo().create({
                "name": name,
                "last_name": last_name,
                "country_code": country_code,
                "phone": phone,
                "email": email,
                "message": message,
            })

            template_client = request.env.ref('Referral-Odoo.email_template_cotacts_client')
            smtp_server = request.env['ir.mail_server'].sudo().search([], limit=1)
            if not smtp_server or not smtp_server.smtp_user:
                return {"success": False, "message": "SMTP server not properly configured"}

            if template_client:
                email_values = {
                    'email_cc': False,
                    'auto_delete': False,
                    'message_type': 'user_notification',
                    'scheduled_date': False,
                    'email_from': smtp_server.smtp_user,
                    'email_to': email
                }
                template_client.sudo().with_context(company_name = company.name).send_mail(contact_form_instance.id, force_send=True, email_values=email_values)

           
            template_company = request.env.ref('Referral-Odoo.email_template_contactus_admin')
            if template_company and company.email:
                email_values_company = {
                    'email_cc': False,
                    'auto_delete': False,
                    'message_type': 'user_notification',
                    'scheduled_date': False,
                    'email_from': smtp_server.smtp_user,
                    'email_to': company.email
                }
                template_company.sudo().with_context().send_mail(contact_form_instance.id, force_send=True, email_values=email_values_company)

            return {
                "success": True,
                "message": "Response recorded and emails sent successfully",
                 
            }

        except Exception as e:
            _logger.error("Error recording contact form: %s", str(e))
            return {"success": False, "message": f"Error: {str(e)}"}


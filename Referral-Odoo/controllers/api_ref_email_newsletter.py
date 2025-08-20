from odoo import http
from odoo.http import request


class NewsletterSubscription(http.Controller):    
    @http.route('/api/ref/newsletter/', auth="public", type="json", cors="*")
    def subscribe_newsletter(self, email):
        try:
            if not email:
                return {"error": "Invalid email"}

            subscriber = request.env["mailing.contact"].sudo().search([
                ("email", "=", email),
                ("opt_out", "=", False)
            ], limit=1)

            if not subscriber:
                subscriber = request.env["mailing.contact"].sudo().search([
                    ("email", "=", email),
                    ("opt_out", "=", True)
                ], limit=1)

                if subscriber:
                    subscriber = request.env["mailing.contact"].sudo().search([
                    ("email", "=", email),
                    ("opt_out", "=", True)
                ], limit=1).write([("opt_out", "=", False)])

                else:
                    subscriber = request.env["mailing.contact"].sudo().create({"email": email})

            newsletter_record_instance = request.env.ref("Referral-Odoo.ref_mailing_list_data")

            newsletter_subscription = request.env["mailing.subscription"].sudo().search([
                ("contact_id", "=", subscriber.id),
                ("list_id", "=", newsletter_record_instance.id)
            ])

            if not newsletter_subscription:
                newsletter_subscription = request.env["mailing.subscription"].sudo().create({
                    "contact_id": subscriber.id,
                    "list_id": newsletter_record_instance.id
                })

                template = request.env.ref("Referral-Odoo.action_newsletter_template")

                smtp_server = request.env['ir.mail_server'].sudo().search([])

                if not smtp_server:
                    return {"error": "STMP server not configured"}

                if not smtp_server.smtp_user:
                    return {"error": "STMP username not configured"}
                
                email_values = {
                    'email_cc': False,
                    'auto_delete': False,
                    'message_type': 'user_notification',
                    'recipient_ids': [],
                    'partner_ids': [],
                    'scheduled_date': False,
                    'email_from': smtp_server.smtp_user,
                    'email_to': subscriber.email
                }
                
                if subscriber and template:
                    status = template.sudo().send_mail(subscriber.id, force_send=True, email_values=email_values)

                    return {"message": "Subscribed to newsletter successfully"}
                
                else:
                    return {"error": "Something went wrong"}

            else:
                return {"message": "Already subscribed to newsletter"}

        except Exception as e:
            return {"error": str(e)}


                            
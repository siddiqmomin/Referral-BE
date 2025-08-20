from odoo import http
from odoo.http import request
import random
import string
import requests

class CustomerLoginController(http.Controller):

    def generate_token(self):
        """Generate a random token."""
        token = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
        return token

    @http.route('/api/ref/allservices/', auth="public", type="json", methods=["POST"], cors="*")
    def all_services(self, user_id=None, otp=None):
        services = request.env["service.service"].sudo().search([])
        service_array = []
        for service in services:
            service_array.append({
                'id' : service.id,
                'name': service.name,
                                  'slug' : service.slug})
        return {"success": True, "services": service_array}



    @http.route('/api/ref/verify_otp/', auth="public", type="json", methods=["POST"], cors="*")
    def verify_otp_signup(self, user_id=None, otp=None):
        if not (user_id and otp):
            return {"success": False, "message": "Invalid request data"}
        
        user_instance = request.env["res.users"].sudo().search([("id","=",user_id),('active','=',False)])

        if otp == user_instance.otp:
            user_instance.sudo().write({ "active": True ,"is_public": True,
            "is_published": True})
            return {"success": True, "message": "otp match"}
        else:
            return {"success": False, "message": "Invalid otp"}

    @http.route('/api/ref/create_user/', auth="public", type="json", methods=["POST"], cors="*")
    def create_user(self, email=None, name=None, mobile=None, password=None, role=None,  confirm_password=None, service_type=None, busines_name=None, other_bussiness=None, busines_type=None ,  documents=[]):
    
        if not (email and name and mobile and password):
            return {"success": False, "message": "Invalid request data"}

        if password != confirm_password:
            return {"success": False, "message": "Passwords do not match"}
        
        user_instance = request.env["res.users"].sudo().search([("login","=",email)])

        if user_instance:
             return {"success": False, "message": "User already exist"}
        
        services = request.env["service.service"].sudo().search([("slug","=",service_type)])
        otps = random.randint(100000, 999999)
        otp = int(otps)
        otp = "0000"

        referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
        comapany_id = int(referral_comapany_id)
        company_instance = request.env['res.company'].sudo().browse(comapany_id)
        all_company_instance = request.env['res.company'].sudo().search([])
        
        user_instance = request.env["res.users"].sudo().search([("login","=",email), ('active','=',False)])

        if user_instance:

            user_instance.sudo().write(
                {
                    "login": email,
                    "mobile": mobile,
                    "name": name,
                    "password": password,
                    "otp" : otp,
                    "role" : role,
                    "company_ids" : all_company_instance,
                    "company_id" : company_instance.id,
                    "service_type" : services,
                    "busines_name" : busines_name,
                    "busines_type" : busines_type,
                    "active": False,
                    "groups_id": [(6, 0, [request.env.ref("base.group_portal").id])],
                }
            )
            delete_doc = request.env["res.users.docs"].sudo().search([("user_id","=",user_instance.id)])
            if delete_doc:
                for doc_de in delete_doc:
                    doc_de.unlink()

            for doc in documents:
                if doc.get("data"):
                    doc_instance = (request.env["res.users.docs"].sudo().create(
                            {
                                "user_id": user_instance.id,
                                "doc_name": doc.get("name",""),
                                "document": doc.get("data",""),
                            }
                        )
                    )

        else:
            user_instance = (request.env["res.users"].sudo().create(
                    {
                        "login": email,
                        "mobile": mobile,
                        "name": name,
                        "password": password,
                        "otp" : otp,
                        "role" : role,
                        "company_ids" : all_company_instance,
                        "company_id" : company_instance.id,
                        "service_type" : services,
                        "busines_name" : busines_name,
                        "busines_type" : busines_type,
                        "other_bussiness":other_bussiness,
                        # "term_condition":term_condition,
                        "active": False,
                        "groups_id": [(6, 0, [request.env.ref("base.group_portal").id])],
                    }
                )
            )
            for doc in documents:
                if doc.get("data"):
                    doc_instance = (request.env["res.users.docs"].sudo().create(
                            {
                                "user_id": user_instance.id,
                                "doc_name": doc.get("name",""),
                                "document": doc.get("data",""),
                            }
                        )
                    )

        template = request.env.ref("Referral-Odoo.new_email_template_signup_otp")
        smtp_server = request.env['ir.mail_server'].sudo().search([], limit=1)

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
            'email_to': email
        }

        if template:
            status = template.sudo().with_context().send_mail(user_instance.id, force_send=True, email_values=email_values)
            if status:
                # return {"success": True, "message": "OTP email sent"}
                return {"success": True, 
                "message": "OTP sent successfully",
                "uid": user_instance.id, 
                }
            else:
                return {"success": False, "message": "Failed to send OTP email"}
        else:
            return {"success": False, "message": "Email template not found"}
        # otp_instance.sudo().unlink()
        
        
        
    @http.route('/api/referral/term_condition', auth="public", type="json", cors="*")
    def user_term_condition(self, user_id=None, term_condition=None):
        
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        
        if term_condition is None:
            return {"success": False, "message": "Term condition value is required"}

 
        user_instance = request.env["res.users"].sudo().search([("id", "=", user_id)], limit=1)

        if not user_instance:
            return {"success": False, "message": "User not found"}

         
        user_instance.sudo().write({
            "term_condition": term_condition
        })

        return {"success": True, "message": "Term condition updated successfully"}


    @http.route('/api/ref/login', auth="public", type="json", cors="*")
    def user_login(self, email=None, password=None):
        try:
            if not email or not password:
                return {"success": False, "message": "Invalid request data"}

            user_instance = request.env['res.users'].sudo().search([
                ('login', '=', email),('active', '=', True)
            ], limit=1)

            if not user_instance:
                return {"success": False, "message": "User does not exist. Please sign up first."}

            if user_instance.id:
                if user_instance.role == "referral_partner":
                    if user_instance.working == False:
                        return {"success": False, "message": "Your account deactivate by admin"}
 
            db_name = request.env.cr.dbname
            try:
                user_id = request.session.authenticate(db_name, email, password)
            except:
                return {"success": False, "message": "Invalid Password"}
            
            user_instance = request.env['res.users'].sudo().browse(user_id)
            # documents = user_instance.user_doc_ids.mapped("is_validated")
            # if len(documents) == 0 or False in documents:
            #     return {"success": False, "message": "account is yet to be validated"}   

            otp = random.randint(100000, 999999)
            otp = "0000"

            user_instance.sudo().write({"otp": otp})

            template = request.env.ref("Referral-Odoo.email_template_verify_otp")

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
                'email_to': email
            }

            if email and template:
                status = template.sudo().send_mail(user_instance.id, force_send=True, email_values=email_values)

                return {"success": True, "message": "OTP email sent"}

            else:
                return {"success": False, "message": "Something went wrong"}

        except Exception as e:
            return {"success": False, "message": str(e)}

    @http.route('/api/ref/social_login', auth="public", type="json", cors="*")
    def user_social_login(self, token=None, email=None):
            try:
                print(token)
                print(email)
                if not token:
                    return {"success": False, "message": "Google token missing"}
             
                google_url = f"https://oauth2.googleapis.com/tokeninfo?id_token={token}"
                res = requests.get(google_url)
                if res.status_code != 200:
                    return {"success": False, "message": "Invalid Google token"}
                
                data = res.json()
                # print(f"dataaaaaaaaaaaaaaaaaaaaaaaa{data}")
                if data.get("aud") != "762598460358-m099tnhjbc15immg9tbip5qnt1jfr00s.apps.googleusercontent.com":
                    return {"success": False, "message": "Token audience mismatch"}
                # email = data.get("email")
                # print(email)
                name = data.get("name")
                if not email:
                    return {"success": False, "message": "Email not found in Google token"}
    
                user_instance = request.env['res.users'].sudo().search([
                    ('login', '=', email),('active', '=', True)
                ], limit=1)
    
                if not user_instance:
                    return {"success": False, "message": "User does not exist. Please sign up first."}
    
                if user_instance.id:
                    if user_instance.role == "referral_partner":
                        if user_instance.working == False:
                            return {"success": False, "message": "Your account deactivate by admin"}
    
     
                otp = random.randint(100000, 999999)
                otp = "0000"
    
                user_instance.sudo().write({"otp": otp})
    
                template = request.env.ref("Referral-Odoo.email_template_verify_otp")
    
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
                    'email_to': email
                }
    
                if email and template:
                    status = template.sudo().send_mail(user_instance.id, force_send=True, email_values=email_values)
    
                    return {"success": True, "message": "OTP email sent"}
    
                else:
                    return {"success": False, "message": "Something went wrong"}
    
                # return {
                #     "success": True,
                #     "message": "Login successful",
                #     "token": token,
                #     "id": user_instance.id,
                #     "role": user_instance.role,
                #     "user_details": {
                #         "id": user_instance.id,
                #         "name": user_instance.name,
                #         "mobile": user_instance.mobile,
                #         "image_1920": f"/web/image?model=res.image&id={user_instance.user_image.id}&field=image" if user_instance.user_image.image else "",
                #         "email": email
                #     }
                # }

            except Exception as e:
                return {"success": False, "message": str(e)}
        

    @http.route('/api/ref/login/confirmation', auth="public", type="json", methods=["POST"], cors="*")
    def login_confirm(self, email=None, otp=None):
        if not (email and otp):
            return {"success": False, "message": "Invalid request data"}

        customer_instance = request.env['res.users'].sudo().search([
            ('login', '=', email), ('active', '=', True)
        ], limit=1)

        if not customer_instance:
            return {"success": False, "message": "User does not exist. Please sign up first."}

        if str(customer_instance.otp) != str(otp):
            return {"success": False, "message": "Invalid OTP"}
     
        token = self.generate_token()
        customer_instance.sudo().write({
            "token": token
        })

        return {"success": True, 
                "message": "Login successful", 
                "token": token, 
                "id": customer_instance.id,
                "role" : customer_instance.role, 
                "user_details": {
                    "id": customer_instance.id,
                    "name": customer_instance.name,
                    "mobile": customer_instance.mobile,
                    "image_1920": f"/web/image?model=res.image&id={customer_instance.user_image.id}&field=image" if customer_instance.user_image.image else "",
                    "email": email
                }
               }

    @http.route('/api/ref/validate_token', auth="public", type="json", methods=["POST"], cors="*")
    def validate_token(self, user_id=None, token=None):
        if not (user_id and token):
            return {"success": False, "message": "Invalid request data"}

        try:
            user = request.env['res.users'].sudo().search([
                ('id', '=', user_id), 
                ('token', '=', token)
            ], limit=1)

            if not user:
                return {"success": False, "message": "Invalid user_id or token"}

            return {"success": True,
                     "message": "Token and user_id are valid",
                       "user_details": {
                            "id": user.id,
                            "name": user.name,
                            "mobile": user.mobile,
                            "email": user.login,
                            "role" : user.role, 
                        }
                    }

        except Exception as e:
            return {"success": False, "message": str(e)}           

    @http.route('/api/ref/update_user_details/', auth="public", type="json", methods=["POST"], cors="*")
    def update_user_details(self, token=None, name=None, mobile=None, email=None, image_1920=None, id=None):
        try:
            if not (token and name and mobile and email):
                return {"success": False, "message": "Invalid request data"}

            # Search for the user with the provided token
            user_instance = request.env['res.users'].sudo().search([('token', '=', token),('id', '=', id)], limit=1)

            if not user_instance:
                return {"success": False, "message": "Invalid token"}

            # Update user details
            user_instance.sudo().write({
                "name": name,
                "mobile": mobile,
                "login": email,
                "image_1920" : image_1920,
                "avatar_128": image_1920,
                "image" : image_1920
            })
            if image_1920:
                updated_user_image = request.env['res.image'].sudo().search([('user_id', '=', user_instance.id)], limit=1)
                if updated_user_image:
                    updated_user_image.write({"image" : image_1920})
                else:
                    updated_user_image_new = request.env['res.image'].sudo().create({"user_id" : user_instance.id,
                        "image" : image_1920})

            updated_user_instance = request.env['res.users'].sudo().search([('id', '=', user_instance.id)], limit=1)

            updated_user_data = {
                "id":updated_user_instance.id,
                "name": updated_user_instance.name,
                "mobile": updated_user_instance.mobile,
                "email": updated_user_instance.login,
                "role" : updated_user_instance.role,
                # "image_1920": f"/web/image?model=res.partner&id={updated_user_instance.partner_id.id}&field=image_1920" if updated_user_instance.partner_id.image_1920 else "", 
                "image_1920": f"/web/image?model=res.image&id={updated_user_instance.user_image.id}&field=image" if updated_user_instance.user_image and updated_user_instance.user_image.image else "",
            }
            return {
                "success": True,
                "message": "User details updated successfully",
                "token":token,
                "data": updated_user_data,
            }

        except Exception as e:
            return {"success": False, "message": str(e)}

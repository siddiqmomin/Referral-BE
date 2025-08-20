from odoo import http
from odoo.http import request
from datetime import datetime, timedelta
import calendar

class ReferralController(http.Controller):

    @http.route('/api/referral/create', auth="public", type="json", methods=["POST"], cors="*")
    def create_referral(self, name=None,  phone=None, email=None, priority=None, description=None, user_id=None, service_id=None, token=None, message=None, expected_budget=None):
        

        if not (name and phone and email):
            return {"success": False, "message": "Invalid request data"}

        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users.id:
            if not users.token == token:
                return {"success": False, "message": "Invalid token"}

            documents = users.user_doc_ids.mapped("is_validated")
            if len(documents) == 0 or False in documents:
                return {"success": False, "message": "account is yet to be validated"}

            
            partner = request.env['res.partner'].sudo().search([('email', '=', email)], limit=1)

            referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
            comapany_id = int(referral_comapany_id)
            company_instance = request.env['res.company'].sudo().browse(comapany_id)

            price_ranges = request.env['ref.ranges'].sudo().search([('min_value', '<=', expected_budget),
            ('max_value', '>=', expected_budget)], limit=1)

            service = request.env['service.service'].sudo().search([('id','=',service_id)], limit=1)

            matching_users = request.env['res.users'].sudo().search([('service_type', '=', service.id),('role','=','coordinate')])
            
    
            
            if not partner:
                partner = request.env['res.partner'].sudo().create({
                    'name': name,
                    'mobile': phone,
                    'email': email,
                    'company_id' : company_instance.id
                })
            else:
                partner.sudo().write({
                    'name': name,
                    'mobile': phone,
                    'email': email,
                    'company_id' : company_instance.id
                })

            default_stage = request.env['crm.stage'].sudo().search([], limit=1)   

            lead_name = name + "-" + service.name    
            
            lead_data = {
                'name': lead_name,
                'phone': phone,
                
                'partner_id': partner.id, 
                'description': description,
                'referral_partner': user_id,
                "company_id":company_instance.id,
                "commission_percentage" : price_ranges.commission_percentage_ref_partner if price_ranges else float(request.env['ir.config_parameter'].sudo().get_param('referral_partner_commission')),
                "commission_percentage_agent" : price_ranges.commission_percentage_agent if price_ranges else float(request.env['ir.config_parameter'].sudo().get_param('referral_agent_commission')),
                'user_id' : False,
                "co_ordinator" : users.my_coordinate if users.my_coordinate.id else matching_users,
                # 'type': 'opportunity',
                'stage_id': default_stage.id if default_stage else False,
                'priority': priority or '0',
                'service_id': service_id,
            
                'token': token,
                'message': message,
                'expected_budget': expected_budget,
                'active': True  
            }

            lead = request.env['crm.lead'].sudo().create(lead_data)
            feedback_message = f"{lead.partner_id.name} - New referral created from {lead.referral_partner.name}"
            feedback_record = request.env['referral.feedback'].sudo().create({
                "feedback": feedback_message,
                "crm_lead_id": lead.id,
                "referral_partner": users.id
            })
            service_name = service.name
            parnter_name= users.name
            created_date=lead.create_date

    
            template = request.env.ref('Referral-Odoo.email_template_referral_client')
            smtp_server = request.env['ir.mail_server'].sudo().search([], limit=1)

            if template and smtp_server:
                partner = request.env['res.partner'].sudo().search([('email', '=', email)], limit=1)
                email_values = {
                    'email_cc': False,
                    'auto_delete': False,
                    'message_type': 'notification',
                    'recipient_ids': [],
                    'partner_ids': [],
                    # 'recipient_ids': [(4, partner.id)],
                    # 'partner_ids': [(4, partner.id)],
                    'scheduled_date': False,
                    'email_from': smtp_server.smtp_user,
                    'email_to': email
                }
                
                
                template.sudo().send_mail(lead.id, email_values=email_values, force_send=True)
            
            
            template1 = request.env.ref('Referral-Odoo.email_template_referral_co_ordinator') 
            if template1 and smtp_server:
                for user in matching_users:
                    email_values_matching_user = {
                        'email_cc': False,
                        'auto_delete': False,
                        'message_type': 'notification',
                        'recipient_ids': [],
                        'scheduled_date': False,
                        'email_from': smtp_server.smtp_user,
                        'email_to': user.login
                    }
                    
                    template1.sudo().with_context({"service_id":service_name,"lead_name":lead_name,"parnter_name":parnter_name,"created_date":created_date}).send_mail(user.id, email_values=email_values_matching_user, force_send=True)


            return {"success": True,
                    "message": "Referral created successfully",
                    }
        else:
           return {"success": False, "message": "User not found"}



    @http.route('/api/referral/all_fetch', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_referrals(self, user_id=None, token=None,start_date=None, end_date=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

        users = request.env['res.users'].sudo().search([('id', '=', user_id)])
        
        if users.id:
            if not users.token == token:
                return {"success": False, "message": "Invalid token"}
        else:
            return {"success": False, "message": "User not found"}
        
        if start_date and end_date:
            leads = request.env['crm.lead'].sudo().search([('referral_partner', '=', users.id),('create_date', '>=', start_date),('create_date', '<=', end_date)])
        else:
            leads = request.env['crm.lead'].sudo().search([('referral_partner', '=', users.id)])

        leads_data = []

        for lead in leads:
            feedback_records = request.env['referral.feedback'].sudo().search([('crm_lead_id', '=', lead.id)])

      
            feedback_list = []
            for feedback in feedback_records:
             feedback_list.append({
                "id": feedback.id,
                "feedback": feedback.feedback,
                "lead_id": lead.id,               
                "user_name": feedback.referral_partner.name if feedback.referral_partner else None,
                "role": feedback.referral_partner.role if feedback.referral_partner and feedback.referral_partner.role else None,
                "date" : feedback.create_date,
                "is_system" : feedback.is_system,
                "image": f"web/image?model=res.users&id={feedback.referral_partner.id}&field=avatar_128" 
            })
            lead_info = {
                "id": lead.id,
                "phone": lead.phone,
                "partner_name": lead.partner_id.name if lead.partner_id else '',
                "partner_email": lead.partner_id.email if lead.partner_id else '',
                "description": lead.description,
                "priority": lead.priority,
                "service_id": lead.service_id.id if lead.service_id else None,
                "service_name": lead.service_id.name if lead.service_id else '',
                "status": lead.stage_id.name if lead.stage_id else None,
                "agent_name":lead.agent_id.name if lead.agent_id else "Not Assigned",
                # "co_ordinator":lead.co_ordinator.name if lead.co_ordinator else None,                
                "message": lead.message,
                "expected_budget": lead.expected_budget,
                "active": lead.active,
                "created_date": lead.create_date,
                "referral_partner": lead.referral_partner.name if lead.referral_partner else None,
                "prize_range_id": lead.prize_range_id.id if lead.prize_range_id else None,
                # "prize_range_name": lead.prize_range_id.name if lead.prize_range_id else '',
                "commission_amount": lead.commission_amount,
                "commission_percentage": lead.commission_percentage,
                "deal_done": lead.deal_done,  
                
                "feedbacks": feedback_list
            }
            leads_data.append(lead_info)

        return {
            "success": True,
            "message": "Referral data fetched successfully",
            "data": leads_data
        }
        


    @http.route('/api/referral/notify', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_refer(self, user_id=None, token=None, notify_id = None, status = True, role=None):

        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users.id:
            if not users.token == token:
                return {"success": False, "message": "Invalid token"}
        else:
           return {"success": False, "message": "User not found"}
        
        if notify_id:
            notice = request.env['referral.feedback'].sudo().search([("id","=", notify_id)])
            notice.sudo().write({'is_read' : False})

        # leads = request.env['crm.lead'].sudo().search([("referral_partner","=", users.id)])
        def notify_dy(leads):
            
            notify = []
            for lead in leads:
                name = lead.partner_id.name
                for message in lead.all_feedback:
                    custom_msg = f"{name} - {message.feedback}"

                    notify.append({
                        "id" : message.id,
                        "description" : custom_msg,
                        "date": message.create_date,
                        "read" : message.is_read
                    })

            sorted_data = sorted(notify, key=lambda x: x['date'], reverse=True)

            return sorted_data
        
        if role == "referral_partner":
            leads = request.env['crm.lead'].sudo().search([("referral_partner", "=", users.id)])
            final = notify_dy(leads)
            return final
        elif role == "coordinate":
            leads = request.env['crm.lead'].sudo().search([("co_ordinator", "in", users.id)])
            final = notify_dy(leads)
            return final
        elif role == "agent":
            leads = request.env['crm.lead'].sudo().search([("agent_id", "=", users.id)])
            final = notify_dy(leads)
            return final
        elif role == "admin":
            leads = request.env['crm.lead'].sudo().search([("referral_partner","!=",False)])
            final = notify_dy(leads)
            return final
         
        

    @http.route('/api/coordinator/referral_data_all', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_data_referrals(self, user_id=None, token=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

        leads_data = []

        if user_id:
            users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
            if not users:
                return {"success": False, "message": "User not found"}
            
    
            for user in users:
                for service in user.service_type: 
                    leads_data.append(service.id)
                    
            leads = request.env['crm.lead'].sudo().search([('service_id.id', '=', leads_data),('co_ordinator','in',user_id)], order='agent_assigned_date desc')

            
            leads_data_data = []

            for lead in leads:
                feedback_records = request.env['referral.feedback'].sudo().search([('crm_lead_id', '=', lead.id)])

      
                feedback_list = []
                for feedback in feedback_records:
                    feedback_list.append({
                        "id": feedback.id,
                        "feedback": feedback.feedback,
                        "lead_id": lead.id,               
                        "user_name": feedback.referral_partner.name if feedback.referral_partner else None,
                        "role": feedback.referral_partner.role if feedback.referral_partner and feedback.referral_partner.role else None,
                        "date" : feedback.create_date,
                        "is_system" : feedback.is_system,
                        "image": f"web/image?model=res.users&id={feedback.referral_partner.id}&field=avatar_128"
                    })
                lead_info = {
                    "id": lead.id,
                    "phone": lead.phone,
                    "partner_name": lead.partner_id.name if lead.partner_id else '',
                    "partner_email": lead.partner_id.email if lead.partner_id else '',
                    "description": lead.description,
                    "priority": lead.priority,
                    "service_id": lead.service_id.id if lead.service_id else None,
                    "service_name": lead.service_id.name if lead.service_id else '',
                    "status": lead.stage_id.name if lead.stage_id else None,
                    "agent_name":lead.agent_id.name if lead.agent_id else "Not Assigned",
                    # "co_ordinator":lead.co_ordinator.name if lead.co_ordinator else None,                
                    "message": lead.message,
                    "expected_budget": lead.expected_budget,
                    "active": lead.active,
                    "created_date": lead.create_date,
                    "referral_partner": lead.referral_partner.name if lead.referral_partner else None,
                    "prize_range_id": lead.prize_range_id.id if lead.prize_range_id else None,
                    "commission_amount": lead.commission_amount,
                    "commission_percentage": lead.commission_percentage,
                    "deal_done": lead.deal_done,  
                    "feedbacks": feedback_list  
                }
                leads_data_data.append(lead_info)

        return {"success": True, "data": leads_data_data}
    
    
     
 
    
    

 

     
 

     
     
     
    
     
     
    
 


























# class UserController(http.Controller):

    # @http.route('/api/abc', auth="public", type="json", methods=["POST"], cors="*")
    # def get_abc(self):
    #     # users = request.env['ir.config_parameter'].sudo().get_param('referral_agent_commission')
    #     # partner = request.env['ir.config_parameter'].sudo().get_param('referral_partner_commission')
    #     return{"agent":float(request.env['ir.config_parameter'].sudo().get_param('referral_agent_commission')),"partner":float(request.env['ir.config_parameter'].sudo().get_param('referral_partner_commission'))}

#         user_data = []
#         for user in users:
#             user_data.append({
#                 'id': user.id,
#                 'name': user.name,
#                 'login': user.login,
#                 'email': user.email,
#                 'active': user.active,
#             })

#         return {
#             "success": True,
#             "data": user_data
#         }


    # @http.route('/api/services/ids', type='json', auth='public', methods=['GET'])
    # def get_all_service_ids(self):
    #     services = request.env['service.service'].sudo().search([])

    #     result = []
    #     for service in services:
    #         result.append({
    #             'id': service.id,
    #             'slug': service.slug,
    #             'name': service.name
    #         })

    #     return {'services': result}



    # @http.route('/api/services/details', type='json', auth='public', methods=['POST'])
    # def get_service_details(self, ids=None):
    #     if ids is None:
    #         return {'error': 'No IDs provided'}
        
    #     if not isinstance(ids, list):
    #         return {'error': 'IDs should be a list'}

    #     ids = [int(id) for id in ids]

    #     services = request.env['service.service'].sudo().search([('id', 'in', ids)])

    #     result = []
    #     for service in services:
    #         result.append({
    #             'id': service.id,
    #             'slug': service.slug,
    #             'name': service.name
    #         })

    #     return {'services': result}
        
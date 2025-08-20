from odoo import http
from odoo.http import request
import io
import base64
import xlsxwriter
from odoo import http
from odoo.http import request
 

class CoordinatorDashboardController(http.Controller):
    @http.route('/api/co_ordinator/all_fetch_agent', auth="public", type="json", methods=["POST"], cors="*")
  
    def fetch_ref_partner(self, user_id=None, token=None, service_id=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

      
        users = request.env['res.users'].sudo().search([('id', '=', user_id)])

      
        if not users or users.token != token:
            return {"success": False, "message": "Invalid token or User not found"}

         
        if not users.role or users.role != 'coordinate':
            return {"success": False, "message": "User does not have the 'coordinate' role"}

       
        user_service_types = users.service_type

        if not user_service_types:
            return {"success": False, "message": "User does not have any associated services"}

        if service_id:
            agents = request.env['res.users'].sudo().search([
                ('role', '=', 'agent'),
                ('service_type', 'in', service_id)  
            ])
        else:
            agents = request.env['res.users'].sudo().search([
                ('role', '=', 'agent'),
                ('service_type', 'in', user_service_types.ids)  
            ])
         

       
        agents_data = []
        for agent in agents:
           
            matching_services = [service.name for service in agent.service_type if service.id in user_service_types.ids]

            service_ids = users.service_type.ids if users.service_type else []
            leads = request.env['crm.lead'].sudo().search([
                ('service_id', 'in', service_ids),
                ('co_ordinator', '=', users.id),
                ('agent_id', '=', agent.id)
            ])

            
            total_leads_count = len(leads)
            won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4])  #  
            pending_count = len([lead for lead in leads if lead.stage_id.id == 1])  #  
            in_progress_count = len([lead for lead in leads if lead.stage_id.id == 2])  #  
            on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])  #  
            rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])  #  


           
            
            agent_info = {
                "id": agent.id,
                "name": agent.name,
                "email": agent.login,
                "service_types": matching_services,
                "total_leads_count" : total_leads_count,
                "won_leads_count" : won_leads_count,
                "pending_count" : pending_count,
                "in_progress_count" : in_progress_count,
                "on_hold_count" : on_hold_count,
                "rejected_count" : rejected_count,
                "status":False if False in agent.user_doc_ids.mapped('is_validated') else True

            }
            agents_data.append(agent_info)

        return {
            "success": True,
            "agents": agents_data
        }
        
            
    
    @http.route('/api/co_ordinator/referral_not_assigned', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_ref_not_assigned(self, user_id=None, token=None, agent_id=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

         
        users = request.env['res.users'].sudo().search([('id', '=', user_id)])
        agent = request.env['res.users'].sudo().search([('id', '=', agent_id)])

       
        if not users or users.token != token:
            return {"success": False, "message": "Invalid token or User not found"}

   
        user_service_types = users.service_type
        agent_service_types = agent.service_type

        
        if not user_service_types:
            return {"success": False, "message": "User does not have any associated services"}

        
        user_service_ids = [service.id for service in user_service_types]
        agent_service_ids = [service.id for service in agent_service_types]

       
        common_services = list(set(user_service_ids) & set(agent_service_ids))

       
        leads = request.env['crm.lead'].sudo().search([
            ('agent_id', '=', False),
            ('co_ordinator', '=', user_id),
            ('service_id', 'in', common_services)
        ])

       
        leads_data = []
        for lead in leads:
         
            lead_services = []
            for service in common_services:
                if service == lead.service_id.id:
                    lead_services.append({
                        "service_id": lead.service_id.id,
                        "service_name": lead.service_id.name,
                    })
            
            leads_data.append({
                "id": lead.id,
                "lead_name": lead.partner_id.name if lead.partner_id.name else '',
                "services": lead_services,
                "expected_budget" : lead.expected_budget 
            })

        return {
            "success": True,
            "agents": leads_data
        }

    
        
    @http.route('/api/co_ordinator/agent/referral_data', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_agent_referrals(self, user_id=None, token=None, agent_id=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

        
        users = request.env['res.users'].sudo().search([('id', '=', user_id)])
        
        
        user = request.env['res.users'].sudo().search([('id', '=', agent_id)], limit=1)
        
        service_ids = users.service_type.ids if users.service_type else []

        if not users:
            return {"success": False, "message": "User not found"}

     
        if not users.role or users.role != 'coordinate':
            return {"success": False, "message": "User does not have the 'coordinate' role"}

         
        if not user:
            return {"success": False, "message": "Agent not found"}

         
       
        agent_image = request.env['res.image'].sudo().search([('user_id', '=', agent_id)], limit=1)
 

        user_data = {
            "name": user.name,
            "agent_id":agent_id,
            "email": user.login,
            "role": user.role,
            "phone": user.mobile,
            "service_type": [service.name for service in user.service_type],
            "business_name": user.busines_name,
            "business_type": user.busines_type,
            "bank_name":user.bank_name,
            "account_name":user.account_name,
            "iban":user.iban,
            "ifsc_code":user.ifsc_code,   
            "swift_bic_code":user.swift_bic_code,   
            "account_type":user.account_type,
            "account_holder_name":user.account_holder_name,
        
            "agent_image_url" : f"/web/image?model=res.image&id={agent_image.id}&field=image"

        }

      
        leads = request.env['crm.lead'].sudo().search([
            ('service_id', 'in', service_ids),
            ('co_ordinator', '=', users.id),
            ('agent_id', '=', agent_id)
        ])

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
                    "date": feedback.create_date,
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
                "agent_name": lead.agent_id.name if lead.agent_id else "Not    Assigned",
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
            leads_data.append(lead_info)

        
        leads_count = len(leads)
        won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4])
        pending_count = len([lead for lead in leads if lead.stage_id.id == 1])
        in_progress_count = len([lead for lead in leads if lead.stage_id.id == 2])
        on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])
        rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])

        return {
            "success": True,
            "message": "Co_ordinator & Agent Referral data fetched successfully",
            "data": leads_data,
            "agent": user_data,
            "total_count": leads_count,
            "won_leads_count": won_leads_count,
            "pending_count": pending_count,
            "in_progress_count": in_progress_count,
            "on_hold_count": on_hold_count,
            "rejected_count": rejected_count,
        }



     
     
    @http.route('/api/co_ordinator/fetch_service', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_co_ordintor_service(self, user_id=None):
    
        if not user_id:
            return {"success": False, "message": "User ID is required"}

 
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users:
            user_services = []

           
            for service in users.service_type:
                user_services.append({
                    "service_id": service.id,
                    "service_type": service.name
                })

          
            if not user_services:
                return {"success": False, "message": "No services found for this user"}

            return {"success": True, "message": user_services}
        
        else:
            return {"success": False, "message": "User not found"}

     

    
    @http.route('/api/co_ordinator/agent/performance_check', auth="public", type="json", methods=["POST"], cors="*")
    def check_agent_performance(self, user_id=None, token=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

       
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if not user:
            return {"success": False, "message": "User not found"}

       
        service_ids = user.service_type.ids if user.service_type else []
        if not service_ids:
            return {"success": False, "message": "User does not have any services"}

        
        agents = request.env['res.users'].sudo().search([
            ('service_type', 'in', service_ids), 
            ('role', '=', 'agent')                
        ])

        if not agents:
            return {"success": False, "message": "No agents found for the services of the user"}

        performance_data = []

        for agent in agents:
            agent_data = {
                "agent": agent.name,
            }

            total_leads_count = 0
            completed_leads_count = 0

          
            for service in user.service_type:
              
                total_leads = request.env['crm.lead'].sudo().search([
                    ('service_id', '=', service.id),
                    ('agent_id', '=', agent.id)
                ])

                
                completed_leads = request.env['crm.lead'].sudo().search([
                    ('service_id', '=', service.id),
                    ('agent_id', '=', agent.id),
                    ('stage_id', '=', 4)   
                ])

                
                total_leads_count_service = len(total_leads)
                completed_leads_count_service = len(completed_leads)

                
                # if total_leads_count_service > 0:
                #     performance_percentage_service = (completed_leads_count_service / total_leads_count_service)
                # else:
                #     performance_percentage_service = 0  

                
                formatted_service_name = service.name.replace(" ", "_")
                # agent_data[f"{formatted_service_name}_count"] = completed_leads_count_service
                agent_data[f"{formatted_service_name}"] = (completed_leads_count_service/total_leads_count_service)*10 if total_leads_count_service > 0 else 0

                
            #     total_leads_count += total_leads_count_service
            #     completed_leads_count += completed_leads_count_service

            
            # if total_leads_count > 0:
            #     performance_percentage_total = (completed_leads_count / total_leads_count)*100
            # else:
            #     performance_percentage_total = 0

             
            # agent_data["performance_percentage"] = round(performance_percentage_total, 2)

         
            performance_data.append(agent_data)

         
        # performance_data.sort(key=lambda x: x["performance_percentage"], reverse=True)

        return {
            "success": True,
            "message": "Agent performance data fetched successfully",
            "data": performance_data
        }
        
        
        
    @http.route('/api/agent/fetch_service_per_count', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_agent_service_status_count(self, user_id=None,token=None):
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        if not token:
           return {"success": False, "message": "Token is required"}

        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users:
            user_services = []

           
            for service in users.service_type:
              
                leads = request.env['crm.lead'].sudo().search([('service_id', '=', service.id), ('agent_id', '=',user_id)])
                
              
                leads_count = len(leads)
                won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4]) 
                pending_count = len([lead for lead in leads if lead.stage_id.id == 1])  
              
                active_count = len([lead for lead in leads if lead.stage_id.id == 2])  
                on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])
                rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])  
                other_status_count =  on_hold_count +active_count + rejected_count
               
                user_services.append({
                    "service_id": service.id,
                    "service_name": service.name,
                    "total_count": leads_count,
                    "won_count": won_leads_count,
                    "not_started_count": pending_count,
                    "other_status_count":other_status_count,
                    
                })
            if not user_services:
                return {"success": False, "message": "No services found for this user"}
            return {"success": True, "message": user_services}
        else:
            return {"success": False, "message": "User not found"}
        



    @http.route('/api/co_ordinate/fetch_service_per_count', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_cordinate_service_status_count(self, user_id=None,token=None):
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        if not token:
           return {"success": False, "message": "Token is required"}

        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users:
            user_services = []
            for service in users.service_type:
              
                leads = request.env['crm.lead'].sudo().search([('service_id', '=', service.id), ('co_ordinator', '=',user_id)])
                leads_count = len(leads)
                active_count = len([lead for lead in leads if lead.stage_id.id == 2])  
                # pending_count = len([lead for lead in leads if lead.stage_id.id == 1]) 
                # on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])
                # won_count = len([lead for lead in leads if lead.stage_id.id == 4]) 
                # rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])  
                # other_status_count = pending_count + on_hold_count + won_count + rejected_count

                user_services.append({
                     "service_name": service.name,
                     "service_active_count": active_count,
                    #  "other_status_count":other_status_count
                    
                    
                })
            if not user_services:
                return {"success": False, "message": "No services found for this user"}
            return {"success": True, "message": user_services}
        else:
            return {"success": False, "message": "User not found"}  
        
        
        
        
    @http.route('/api/token/validate', auth="public", type="json", methods=["POST"], cors="*")
    def validate_token(self, user_id=None, token=None):
       
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        if not token:
            return {"success": False, "message": "Token is required"}

        
        user = request.env['res.users'].sudo().search([('id', '=', user_id), ('token', '=', token)], limit=1)

        
        if user:
            return {"success": True, "message": "Token is valid"}
        else:
            return {"success": False, "message": "Invalid token or user not found"}



                


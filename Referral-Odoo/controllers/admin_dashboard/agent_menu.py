from odoo import http
from odoo.http import request



class Admin_Agent_Menu(http.Controller):
   
    
    @http.route('/api/ref/admin/agent_menu_data', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_admin_agent(self, user_id=None, token=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

       
        users = request.env['res.users'].sudo().search([('id', '=', user_id)])

       
        if not users or users.token != token:
            return {"success": False, "message": "Invalid token or User not found"}

        
        user_service_types = users.service_type
        
       
        agents = request.env['res.users'].sudo().search([
            ('role', '=', 'agent'),
            
        ])

        agents_data = []
        for agent in agents:
           
            leads = request.env['crm.lead'].sudo().search([
                ('agent_id', '=', agent.id) 
            ])
            total_leads_count = len(leads)
            won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4])   
            pending_count = len([lead for lead in leads if lead.stage_id.id == 1])   
            in_progress_count = len([lead for lead in leads if lead.stage_id.id == 2])  
            on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])  
            rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])    
       
            agent_info = {
                "id": agent.id,
                "name": agent.name,
                "email": agent.login,
                "service_types": [ser.name for ser in agent.service_type],
                "total_leads_count": total_leads_count,
                "won_leads_count": won_leads_count,
                "pending_count": pending_count,
                "in_progress_count": in_progress_count,
                "on_hold_count": on_hold_count,
                "rejected_count": rejected_count,
                "total_withdraw":agent.total_withdraw,
                "total_comission":agent.total_commission,
                "total_pending":agent.total_pending,
               

                
            }
            agents_data.append(agent_info)

        return {
            "success": True,
            "agents": agents_data
        }



    @http.route('/api/admin/agent_profile_referrals', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_admin_referrals(self, user_id=None, token=None, agent_id=None):
        if not token:
            return {"success": False, "message": "Token is missing"} 
        users = request.env['res.users'].sudo().search([('id', '=', user_id)])   
        user = request.env['res.users'].sudo().search([('id', '=', agent_id)], limit=1)
        service_ids = users.service_type.ids if users.service_type else []
        if not users:
            return {"success": False, "message": "User not found"}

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
            "agent_image_url" : f"/web/image?model=res.image&id={agent_image.id}&field=image"

        }   
        leads = request.env['crm.lead'].sudo().search([
            # ('service_id', 'in', service_ids),
           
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
                "agent_name": lead.agent_id.name if lead.agent_id else "Not Assigned",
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
            "message": "Agent Referral data fetched successfully",
            "agent": user_data,
            "total_count": leads_count,
            "won_leads_count": won_leads_count,
            "pending_count": pending_count,
            "in_progress_count": in_progress_count,
            "on_hold_count": on_hold_count,
            "rejected_count": rejected_count,
            "referral": leads_data,
        }
        
        
        
    @http.route('/api/admin/referral_not_assigned', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_admin_ref_not_assigned(self, user_id=None, token=None, agent_id=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

         
        users = request.env['res.users'].sudo().search([('id', '=', user_id)])
        agent = request.env['res.users'].sudo().search([('id', '=', agent_id)])

       
        if not users or users.token != token:
            return {"success": False, "message": "Invalid token or User not found"}

   
        agent_service_types = agent.service_type

        
        # if not user_service_types:
        #     return {"success": False, "message": "User does not have any associated services"}

        

        agent_service_ids = [service.id for service in agent_service_types]

       
        leads = request.env['crm.lead'].sudo().search([
            ('agent_id', '=', False),
            # ('co_ordinator', '=', user_id),
            ('service_id', 'in', agent_service_ids)
        ])

       
        leads_data = []
        for lead in leads:
         
            lead_services = []
            for service in agent_service_types:
                if service.id == lead.service_id.id:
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

        
        
        
    
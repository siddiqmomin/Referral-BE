from odoo import http
from odoo.http import request
from odoo import http
from odoo.http import request
 

class AgentMenuController(http.Controller):

    @http.route('/api/agents/referral_data', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_agent_data_referrals(self, token=None, user_id=None,start_date=None, end_date=None):
        if not token:
            return {"success": False, "message": "Token is missing"}
        
        users = request.env['res.users'].sudo().search([('id', '=', user_id)])
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        service_ids = users.service_type.ids if users.service_type else []

        if not users:
            return {"success": False, "message": "User not found"}

        if not user:
            return {"success": False, "message": "Agent not found"}
 
        user_data = {
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "phone": user.phone,
            "service_type": [service.name for service in user.service_type],
            "business_name": user.busines_name,
            "business_type": user.busines_type,
            "profile_image": f"/web/image?model=res.image&id={user.user_image.id}&field=image" if user.user_image and user.user_image.image else "",
        }
        leads = request.env['crm.lead'].sudo().search([
            ('service_id', 'in', service_ids),            
            ('agent_id', '=', user_id),
            ('create_date', '>=', start_date) if start_date else (),
           ('create_date', '<=', end_date) if end_date else ()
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
 
        return {
            "success": True,
            "message": "Agent Referral data fetched successfully",
            "data": leads_data,
            "agent_data":user_data
            
        }
    
    

    @http.route('/api/referral/change_status', auth="public", type="json", methods=["POST"], cors="*")
    def change_status(self, user_id=None, token=None, lead_id=None, new_stage_id=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

        if not user_id:
            return {"success": False, "message": "User ID is required"}

        if not lead_id or not new_stage_id:
            return {"success": False, "message": "Lead ID and new stage ID are required"}

        
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if not user:
            return {"success": False, "message": "User not found"}

        
        lead = request.env['crm.lead'].sudo().search([('id', '=', lead_id)], limit=1)
        if not lead:
            return {"success": False, "message": "Lead not found or not assigned to the user"}

       
        stage = request.env['crm.stage'].sudo().search([('id', '=', new_stage_id)], limit=1)
        if not stage:
            return {"success": False, "message": f"Invalid stage ID: {new_stage_id}"}

        old_status = lead.stage_id.name
        # lead.write({'stage_id': stage.id})
        if user.role != 'agent':
            lead.write({'stage_id': stage.id,
            "agent_id": False})
        else:
            lead.write({'stage_id': stage.id})
       
        feedback_message = f" The task has been successfully moved from  {old_status} to {lead.stage_id.name} by {user.name}"
        feedback_record = request.env['referral.feedback'].sudo().create({
            "feedback": feedback_message,
            "crm_lead_id": lead.id,
            "referral_partner": user.id, 
        })

        return {
            "success": True,
            "message": f"Lead status updated to {stage.name}",
            "data": {
                "lead_id": lead.id,
                "new_stage_id": lead.stage_id.id,
                "new_stage_name": lead.stage_id.name
            }
        }



    @http.route('/api/referral/lost_reasons', auth="public", type="json", methods=["POST"], cors="*")
    def referral_lost_reasons(self, user_id=None):
        lost_reasons = request.env['crm.lost.reason'].sudo().search([])
        lost_reason_read= []

        for lost_reason in lost_reasons:
            lost_reason_read.append({
                "id": lost_reason.id,
                "name": lost_reason.name,
            })
        return lost_reason_read



    @http.route('/api/referral/lost_record', auth="public", type="json", methods=["POST"], cors="*")
    def referral_lost_record(self, user_id=None, token=None,lead_id=None,lost_reason_id=None,lost_feedback=None):

        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if user.id:
            if user.token != token:
                return {"success": False, "message": "Invalid token"}

            lead_reasons = request.env['crm.lead.lost'].sudo().create({
                "lead_ids" : [lead_id],
                "lost_reason_id" : lost_reason_id,
                "lost_feedback" : lost_feedback
            })
            
            return {"success": True, "message": "lost reasons store"}
        else:
            return {"success": False, "message": "User not found"}



    @http.route('/api/ref/losts', auth="public", type="json", methods=["POST"], cors="*")
    def ref_losts(self, user_id=None, token=None,lead_id=None,lost_reason_id=None,lost_feedback=None):
        lead_reasons = request.env['crm.lead.lost'].sudo().search([('lead_ids','=',lead_id)])
        aa = lead_reasons.read()

        return aa

        #     lead_reasons = request.env['referral.lead.lost'].sudo().create({
        #         "crm_lead_id" : lead_id,
        #         "crm_lost_reason" : lost_reason_id,
        #         "feedback" : lost_feedback,
        #         "user_id" : user.id
        #     })

        #     return {"success": True, "message": "lost reasons store"}


        
     
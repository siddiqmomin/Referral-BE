

from odoo import http
from odoo.http import request



class Admin_Referrals_Menu(http.Controller):
 
    @http.route('/api/admin/all_fetch_referrals', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_admin_referrals(self, user_id=None, token=None,start_date=None, end_date=None):
            if not token:
                return {"success": False, "message": "Token is missing"}

            users = request.env['res.users'].sudo().search([('id', '=', user_id)])
            
            if users.id:
                if not users.token == token:
                    return {"success": False, "message": "Invalid token"}
            else:
                return {"success": False, "message": "User not found"}
            
            if start_date and end_date:
                leads = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),('referral_partner','!=',False)])
            else:
                leads = request.env['crm.lead'].sudo().search([('referral_partner','!=',False)])

         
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
                     "co_ordinator": ", ".join(lead.co_ordinator.mapped('name')) if lead.co_ordinator else None,
              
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
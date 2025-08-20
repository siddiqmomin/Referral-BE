from odoo import http
from odoo.http import request
from odoo import fields

import random
import string

class CoordinateReferralController(http.Controller):
    @http.route('/api/ref/all_agent', auth="public",methods=['POST'], type="json", cors="*")
    def AllAgent(self, id=None, token=None, service_id = None):
        coordinate = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)

        if coordinate.id:
            if not coordinate.token == token:               
                return {"success": False, "message": "Invalid token"}
            
        agents = request.env['res.users'].sudo().search([('service_type', 'in', service_id),('role','=', 'agent')])
        

        all_agent = []
        for agent in agents:
            won_leads_count = 0 
            pending_count = 0  
            in_progress_count = 0  
            on_hold_count = 0 
            rejected_count = 0
            leads = request.env['crm.lead'].sudo().search([('agent_id', '=', agent.id),('service_id','=', service_id)])

            # for lead in leads:
            won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4])  
            pending_count = len([lead for lead in leads if lead.stage_id.id == 1])  
            in_progress_count = len([lead for lead in leads if lead.stage_id.id == 2])  
            on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])  
            rejected_count = len([lead for lead in leads if lead.stage_id.id == 5]) 


            



            invalid = agent.user_doc_ids.mapped('is_validated')
            if not False in invalid:
                all_agent.append({
                    'id' : agent.id,
                    'name' : agent.name,
                    'Won' : won_leads_count,
                    'in_progress' : in_progress_count,
                    'on_hold' : on_hold_count,
                    'lost' : rejected_count,
                    'not_started' :pending_count
                })
        return {"success": True, "message": all_agent}
    

    @http.route('/api/ref/assign_agent', auth="public",methods=['POST'], type="json", cors="*")
    def AssignAgent(self, id=None, token=None,referral_id= None, agent_id = None):
        coordinate = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)

        if coordinate.id:
            if not coordinate.token == token:               
                return {"success": False, "message": "Invalid token"}

        leads = request.env['crm.lead'].sudo().search([('id', '=', referral_id)], limit=1)  

        agent = request.env['res.users'].sudo().search([('id', '=', agent_id)], limit=1) 
        if agent.id: 
            feedback_message = f"Agent assigned {agent.name} successfully."
            update_lead = leads.sudo().write({"agent_id" : agent.id,
                                              "agent_assigned_date": fields.Datetime.now(),
                                              
                                              })
            feedback_record = request.env['referral.feedback'].sudo().create({
                "feedback": feedback_message,
                "crm_lead_id": referral_id,
                "referral_partner": coordinate.id, 
            })
            if coordinate.role == 'admin':
                name = "abhi"
                escalation = request.env['ref.escalation'].sudo().create({
                                'user_id':leads.co_ordinator.id,
                                'lead_id': leads.id,
                                'message': name,
                                'number' : leads.escalation_count + 1
                            })
                leads.sudo().write({'escalation_count' : leads.escalation_count + 1})
        else:
            return {"success": False, "message": " failed Agent assign"}
        if update_lead:
            return {"success": False, "message": " failed Agent assign"}
        else: 
            return {"success": True, "message": "Agent assign" , "agent_id": agent.id,
                "agent_assigned_date": fields.Datetime.now(),}
    
  
    @http.route('/api/referral/fetch_service', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_referrals(self, user_id=None, agent_id=None, token=None):
  
        users = request.env['res.users'].sudo().search([('id', '=', user_id)],limit=1)
        agent = request.env['res.users'].sudo().search([('id', '=', agent_id)],limit=1)
        if users.id:
            if not users.token == token:
                return {"success": False, "message": "Invalid token"}
                
            user_services= []
            invalid = users.service_type.mapped('id')
            if agent_id:
                for service in agent.service_type:
                    if service.id in invalid:
                        user_services.append({
                            "service_id":service.id,
                            "service_type": service.name
                        })
            else:
                for service in users.service_type:
                    user_services.append({
                        "service_id":service.id,
                        "service_type": service.name
                    })
            return {"success": True, "message": user_services}
        else:
            return {"success": False, "message": "User not found"}

        
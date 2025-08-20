from odoo import http ,fields
from odoo.http import request
from datetime import datetime, timedelta
from datetime import datetime

 
class AdminFinancialOverviewDashboard(http.Controller):
    
    @http.route('/api/admin/financialoverview', auth="public", methods=['POST'], type="json", cors="*")
    def admin_all_financial_overview(self, user_id=None, token=None, start_date=None, end_date=None):
        
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        if not token:
            return {"success": False, "message": "Token is required"}
        users = request.env['res.users'].sudo().search([('id', '=', user_id), ('token', '=', token)], limit=1)
        if not users:
            return {"success": False, "message": "Invalid User ID or Token"}
        total_target = request.env['ir.config_parameter'].sudo().get_param('all_total_target', default=False)
        domain = [('stage_id', 'in', [4, 5,3,1,2])]
        if start_date:
            domain.append(('create_date', '>=', start_date))
        if end_date:
            domain.append(('create_date', '<=', end_date))
        leads = request.env['crm.lead'].sudo().search(domain)
        response = {}
        if total_target:
            response['total_target'] = total_target
        else:
            response['error'] = 'Configuration settings not found or incomplete.'
        service_summary = {}
        for lead in leads:
            if lead.stage_id.id == 4 and lead.service_id: 
                if lead.service_id.id not in service_summary:
                    service_summary[lead.service_id.id] = {
                        'service_name': lead.service_id.name,
                        'total_service_won': 0.0   
                    }
                service_summary[lead.service_id.id]['total_service_won'] += float(lead.expected_budget or 0)
        total_won_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 4)
        total_lost_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 5)
        total_on_hold_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 3)
        total_in_progress_budget = sum(float(lead.expected_budget  or 0) for lead in leads if lead.stage_id.id == 2)
        total_pending_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 1)
        total_achived =total_on_hold_budget + total_in_progress_budget + total_pending_budget + total_lost_budget +total_won_budget
        response['total_achived'] = total_achived
        response['total_won'] = total_won_budget
        response['total_lost'] = total_lost_budget
       
        leads_info = []
        for lead in leads:
          if lead.stage_id.id in [4, 5]:
            lead_info = {
                "id": lead.id,
                "name": lead.partner_id.name if lead.partner_id else '',
                "service_name": lead.service_id.name if lead.service_id else '',
                "status": lead.stage_id.name if lead.stage_id else None,
                "date": lead.create_date.strftime("%Y-%m-%d") if lead.create_date else None,
                "amount": lead.expected_budget,
            }
            leads_info.append(lead_info)
        service_targets = request.env['service.service.target'].sudo().search([])
        response['service_admin_targets'] = [{
            'service_name': target.service_name.name if target.service_name else '',
            'target': target.target
        } for target in service_targets]
        
        response['services_per_targets'] = [{
            'service_name': summary['service_name'],
            'total_service_won': summary['total_service_won']
        } for service_id, summary in service_summary.items()]
        response['leads_info'] = leads_info
        return response



    @http.route('/api/admin/comissionbreakout', auth="public", methods=['POST'], type="json", cors="*")
    def admin_all_comission_breakout(self, user_id=None, token=None, start_date=None, end_date=None):    
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        if not token:
            return {"success": False, "message": "Token is required"}
        
        users = request.env['res.users'].sudo().search([('id', '=', user_id), ('token', '=', token)], limit=1)
        
        if not users:
            return {"success": False, "message": "Invalid User ID or Token"}
        filter_won = [('stage_id', '=', 4)] 
        if start_date:
            filter_won.append(('create_date', '>=', start_date))
        if end_date:
            filter_won.append(('create_date', '<=', end_date))
        leads = request.env['crm.lead'].sudo().search(filter_won)
        response = {}
        leads_info = []
        for lead in leads:
            expected_budget = float(lead.expected_budget) if lead.expected_budget else 0.0
            referral_amout = 0.0
            agent_amout = 0.0
            company_net_gross = 0.0    
            if lead.commission_percentage:
                referral_amout = expected_budget * (lead.commission_percentage / 100)
            if lead.commission_percentage_agent:
                agent_amout = expected_budget * (lead.commission_percentage_agent / 100) 
            company_net_gross = expected_budget - (referral_amout + agent_amout)
            formatted_date = lead.create_date.strftime("%Y-%m-%d") if lead.create_date else None
            lead_info = {
                "id": lead.id,
                "name": lead.partner_id.name if lead.partner_id else '',
                "service_name": lead.service_id.name if lead.service_id else '',
                "status": lead.stage_id.name if lead.stage_id else None,
                "date": lead.create_date, 
                "gross_amount": expected_budget,
                "agent_name": lead.agent_id.name if lead.agent_id else "Not Assigned",
                "agent_amount": agent_amout,  
                "referral_partner": lead.referral_partner.name if lead.referral_partner else None,
                "referral_amout": referral_amout,  
                "net_gross": company_net_gross
            }
            leads_info.append(lead_info)
        response['leads_info'] = leads_info
        return response


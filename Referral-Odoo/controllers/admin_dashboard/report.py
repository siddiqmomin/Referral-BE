import io
import base64
import xlsxwriter
from odoo import http
from odoo.http import request, Response


class ReferralExportAPI(http.Controller):

    @http.route('/api/admin/referral_data_export', auth="public", type="json", methods=["POST"], cors="*")
    def referral_data_export_admin(self, user_id=None, token=None,lead_ids=None, **kwargs):
        if not token:
            return {"success": False, "message": "Token is missing"}

        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if not user:
            return {"success": False, "message": "User not found"}

        if not user.token == token:
            return {"success": False, "message": "Invalid token"}
        leads = request.env['crm.lead'].sudo().search([('id', 'in', lead_ids)])

        
        if not leads:
            return {"success": False, "message": "No leads found"}

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Referral Data")
        worksheet.write(0, 0, 'Lead ID')
        worksheet.write(0, 1, 'Partner Name')
        worksheet.write(0, 2, 'Partner Email')
        worksheet.write(0, 3, 'Phone')
        worksheet.write(0, 4, 'Service Name')
        worksheet.write(0, 5, 'Status')
        worksheet.write(0, 6, 'Agent Name')
        worksheet.write(0, 7, 'Expected Budget')
        worksheet.write(0, 8, 'Referral Partner')
        row_idx = 1

        for lead in leads:
            worksheet.write(row_idx, 0, lead.id)
            worksheet.write(row_idx, 1, lead.partner_id.name if lead.partner_id else '')
            worksheet.write(row_idx, 2, lead.partner_id.email if lead.partner_id else '')
            worksheet.write(row_idx, 3, lead.phone)
            worksheet.write(row_idx, 4, lead.service_id.name if lead.service_id else '')
            worksheet.write(row_idx, 5, lead.stage_id.name if lead.stage_id else '')
            worksheet.write(row_idx, 6, lead.agent_id.name if lead.agent_id else 'Not Assigned')
            worksheet.write(row_idx, 7, lead.expected_budget)
            worksheet.write(row_idx, 8, lead.referral_partner.name if lead.referral_partner else '')
            
            row_idx += 1

        workbook.close()  
        output.seek(0)
        file_data = base64.b64encode(output.read()).decode('utf-8')

        return {
            'file_data': file_data,
            'filename': 'admin_referral_report.xlsx',
        }
 


    @http.route('/api/admin/agent_commission/excel', auth="public", type="json", methods=["POST"], cors="*")
    def agent_commission_export(self, user_id=None, token=None, agent_ids=None, **kwargs):
        
        if not token:
            return {"success": False, "message": "Token is missing"}

      
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if not user:
            return {"success": False, "message": "User not found"}

        if not user.token == token:
            return {"success": False, "message": "Invalid token"}

       
        if not agent_ids:
            return {"success": False, "message": "Agent IDs are missing"}

        agents = request.env['res.users'].sudo().search([('role', '=', 'agent'), ('id', 'in', agent_ids)])

       
        if not agents:
            return {"success": False, "message": "No agents found"}

        
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Agent Commission Data")

        
        worksheet.write(0, 0, 'Agent ID')
        worksheet.write(0, 1, 'Agent Name')
        worksheet.write(0, 2, 'Email')
        worksheet.write(0, 3, 'Total Commission')
        worksheet.write(0, 4, 'Total Withdraw')
        worksheet.write(0, 5, 'Total Pending')
        worksheet.write(0, 6, 'Role')
        row_idx = 1

        
        for agent in agents:
           
            total_commission = agent.total_commission
            total_withdraw = agent.total_withdraw
            total_pending = agent.total_pending
            role = agent.role

            worksheet.write(row_idx, 0, agent.id)
            worksheet.write(row_idx, 1, agent.name)
            worksheet.write(row_idx, 2, agent.login)  
            worksheet.write(row_idx, 3, total_commission)
            worksheet.write(row_idx, 4, total_withdraw)
            worksheet.write(row_idx, 5, total_pending)
            worksheet.write(row_idx, 6, role)
            row_idx += 1
        workbook.close()
        output.seek(0)
        file_data = base64.b64encode(output.read()).decode('utf-8')
        return {
            'file_data': file_data,
            'filename': 'admin_agent_commission_report.xlsx',
        }
        


    @http.route('/api/admin/referral_partner_commission/excel', auth="public", type="json", methods=["POST"], cors="*")
    def refpartner_commission_export(self, user_id=None, token=None, ref_ids=None, **kwargs):
        
        if not token:
            return {"success": False, "message": "Token is missing"}

      
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if not user:
            return {"success": False, "message": "User not found"}
        if not user.token == token:
            return {"success": False, "message": "Invalid token"}
        if not ref_ids:
            return {"success": False, "message": "Agent IDs are missing"}
        
        agents = request.env['res.users'].sudo().search([('role', '=', 'referral_partner'), ('id', 'in', ref_ids)])
        if not agents:
            return {"success": False, "message": "No referral found"}
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Agent Commission Data")

        
        worksheet.write(0, 0, 'Referral Partner ID')
        worksheet.write(0, 1, 'Name')
        worksheet.write(0, 2, 'Email')
        worksheet.write(0, 3, 'Total Commission')
        worksheet.write(0, 4, 'Total Withdraw')
        worksheet.write(0, 5, 'Total Pending')
        worksheet.write(0, 6, 'Role')
        row_idx = 1
        for agent in agents:
            total_commission = agent.total_commission
            total_withdraw = agent.total_withdraw
            total_pending = agent.total_pending
            role = agent.role
        
            worksheet.write(row_idx, 0, agent.id)
            worksheet.write(row_idx, 1, agent.name)
            worksheet.write(row_idx, 2, agent.login)  
            worksheet.write(row_idx, 3, total_commission)
            worksheet.write(row_idx, 4, total_withdraw)
            worksheet.write(row_idx, 5, total_pending)
            worksheet.write(row_idx, 6, role)
            row_idx += 1
        workbook.close()
        output.seek(0)
        file_data = base64.b64encode(output.read()).decode('utf-8')
        return {
            'file_data': file_data,
            'filename': 'admin_refrerral_commission_report.xlsx',
        }
        
 

    @http.route('/api/admin/financialoverview/excel', auth="public", methods=['POST'], type="json", cors="*")
    def financial_overview_export(self, user_id=None, token=None, start_date=None, end_date=None, **kwargs):
        
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        if not token:
            return {"success": False, "message": "Token is required"}
        
        users = request.env['res.users'].sudo().search([('id', '=', user_id), ('token', '=', token)], limit=1)
        if not users:
            return {"success": False, "message": "Invalid User ID or Token"}

      
        total_target = request.env['ir.config_parameter'].sudo().get_param('all_total_target', default=False)
        domain = [('stage_id', 'in', [4, 5, 3, 1, 2])]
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
 
        total_won_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 4)
        total_lost_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 5)
        total_on_hold_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 3)
        total_in_progress_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 2)
        total_pending_budget = sum(float(lead.expected_budget or 0) for lead in leads if lead.stage_id.id == 1)
        total_achieved = total_on_hold_budget + total_in_progress_budget + total_pending_budget + total_lost_budget + total_won_budget
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Financial Overview")
        worksheet.write(0, 0, 'Stage')
        worksheet.write(0, 1, 'Total Budget') 
        worksheet.write(1, 0, 'Won')
        worksheet.write(1, 1, total_won_budget)
        worksheet.write(2, 0, 'Lost')
        worksheet.write(2, 1, total_lost_budget)
        worksheet.write(3, 0, 'Total Achieved')
        worksheet.write(3, 1, total_achieved)
        worksheet.write(5, 0, 'Service Name')
        worksheet.write(5, 1, 'Total Service Won')

        row_idx = 6
        service_summary = {}
        for lead in leads:
            if lead.stage_id.id == 4 and lead.service_id:
                if lead.service_id.id not in service_summary:
                    service_summary[lead.service_id.id] = {
                        'service_name': lead.service_id.name,
                        'total_service_won': 0.0
                    }
                service_summary[lead.service_id.id]['total_service_won'] += float(lead.expected_budget or 0)

        for service_summary_data in service_summary.values():
            worksheet.write(row_idx, 0, service_summary_data['service_name'])
            worksheet.write(row_idx, 1, service_summary_data['total_service_won'])
            row_idx += 1

       
        workbook.close()
        output.seek(0)

        
        file_data = base64.b64encode(output.read()).decode('utf-8')

        return {
            'file_data': file_data,
            'filename': 'financial_overview_report.xlsx',
        }



    @http.route('/api/admin/servicewise/excel', auth="public", methods=['POST'], type="json", cors="*")
    def admin_all_comission_service_wise_excel(self, user_id=None, token=None, lead_ids=None):
        
        if not user_id:
            return {"success": False, "message": "User ID is required"}
        
        if not token:
            return {"success": False, "message": "Token is required"}
        
        users = request.env['res.users'].sudo().search([('id', '=', user_id), ('token', '=', token)], limit=1)
        
        if not users:
            return {"success": False, "message": "Invalid User ID or Token"}
        
        filter_won = [('stage_id', '=', 4)]
        
        # if start_date:
        #     filter_won.append(('create_date', '>=', start_date))
        
        # if end_date:
        #     filter_won.append(('create_date', '<=', end_date))

        if lead_ids:
            filter_won.append(('id', 'in', lead_ids))
        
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

        
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Commission Breakout")

       
        worksheet.write(0, 0, 'ID')
        worksheet.write(0, 1, 'Partner Name')
        worksheet.write(0, 2, 'Service Name')
        worksheet.write(0, 3, 'Status')
        worksheet.write(0, 4, 'Date')
        worksheet.write(0, 5, 'Gross Amount')
        worksheet.write(0, 6, 'Agent Name')
        worksheet.write(0, 7, 'Agent Amount')
        worksheet.write(0, 8, 'Referral Partner')
        worksheet.write(0, 9, 'Referral Amount')
        worksheet.write(0, 10, 'Net Gross')

         
        for row_idx, lead_info in enumerate(leads_info, start=1):
            worksheet.write(row_idx, 0, lead_info["id"])
            worksheet.write(row_idx, 1, lead_info["name"])
            worksheet.write(row_idx, 2, lead_info["service_name"])
            worksheet.write(row_idx, 3, lead_info["status"])
            worksheet.write(row_idx, 4, lead_info["date"])
            worksheet.write(row_idx, 5, lead_info["gross_amount"])
            worksheet.write(row_idx, 6, lead_info["agent_name"])
            worksheet.write(row_idx, 7, lead_info["agent_amount"])
            worksheet.write(row_idx, 8, lead_info["referral_partner"])
            worksheet.write(row_idx, 9, lead_info["referral_amout"])
            worksheet.write(row_idx, 10, lead_info["net_gross"])

        
        workbook.close()
        output.seek(0)

       
        file_data = base64.b64encode(output.read()).decode('utf-8')

        
        return {
            'file_data': file_data,
            'filename': 'commission_service_report.xlsx',
        }



    @http.route('/api/admin/coordinate/excel', auth="public", methods=['POST'], type="json", cors="*")
    def admin_coordinate_performs_excel(self, user_id=None, token=None,start_date=None, end_date=None, coordinate_ids=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if user.id:
            if token != user.token:
                return {"success": False, "message": "Invalid Token"}
            escalations_report = []
            
            if coordinate_ids:
                for coordinate in coordinate_ids:
                    escalations = request.env['ref.escalation'].sudo().search([('user_id', '=', coordinate),('create_date', '>=', start_date),('create_date', '<=', end_date)])

                    for escalation in escalations:

                        escalations_report.append({
                            'name': escalation.user_id.name,
                            'id': escalation.user_id.id,
                            'lead_id': escalation.lead_id.name,
                            'message': escalation.message,
                            'number' : escalation.number})

                sorted_data = sorted(escalations_report, key=lambda x: x['id'], reverse=True)

                # sorted_data = escalations_report

                output = io.BytesIO()
                workbook = xlsxwriter.Workbook(output)
                worksheet = workbook.add_worksheet("Referral Data")
                worksheet.write(0, 0, 'User Name')
                worksheet.write(0, 1, 'Refferal Name')
                worksheet.write(0, 2, 'escalation message')
                worksheet.write(0, 3, 'escalation number')
                # worksheet.write(0, 4, 'ids')

                for row_idx, lead_info in enumerate(sorted_data, start=1):
                    worksheet.write(row_idx, 0, lead_info["name"])
                    worksheet.write(row_idx, 1, lead_info["lead_id"])
                    worksheet.write(row_idx, 2, lead_info["message"])
                    worksheet.write(row_idx, 3, lead_info["number"])
                    # worksheet.write(row_idx, 4, lead_info["id"])

                workbook.close()
                output.seek(0)

            
                file_data = base64.b64encode(output.read()).decode('utf-8')

        
                return {
                    'file_data': file_data,
                    'filename': 'commission_service_report.xlsx',
                    "sorted_data" : sorted_data
                }

            else:
                return {"success": False, "message": "Not select coordinate"}

        else:
            return {"success": False, "message": "user is not found"}


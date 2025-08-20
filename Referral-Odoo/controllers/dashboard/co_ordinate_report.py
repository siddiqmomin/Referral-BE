import io
import base64
import xlsxwriter
from odoo import http
from odoo.http import request

class AgentLeadReportController(http.Controller):


    @http.route('/api/co_ordinator/agent/agent_referral_data/export', auth="public", type="json", methods=["POST"], cors="*")
    def user_agent_export(self, user_id=None, token=None, agent_ids=None, **kwargs):
            
            if not token:
                return {"success": False, "message": "Token is missing"}

            
            user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
            
            if not user:
                return {"success": False, "message": "User not found"}

            
            if not user.role or user.role != 'coordinate':
                return {"success": False, "message": "User does not have the 'coordinate' role"}

         
            output = io.BytesIO()
            workbook = xlsxwriter.Workbook(output)
            worksheet = workbook.add_worksheet("Lead Report")

            
          
            worksheet.write(0, 0, 'Agent ID')
            worksheet.write(0, 1, 'Agent Name')  # Added Agent Name
            # worksheet.write(0, 2, 'Agent Email')  # Added Agent Email
            # worksheet.write(0, 3, 'Agent Phone')  # Added Agent Phone
            worksheet.write(0, 3, 'Total Leads Count')
            worksheet.write(0, 4, 'Won Leads Count')
            worksheet.write(0, 5, 'Pending Leads Count')
            worksheet.write(0, 6, 'In Progress Leads Count')
            worksheet.write(0, 7, 'On Hold Leads Count')
            worksheet.write(0, 8, 'Rejected Leads Count')

            row_idx = 1  
            
             
            for agent_id in agent_ids:
                 
                agent = request.env['res.users'].sudo().search([('id', '=', agent_id)], limit=1)

                if not agent:
                    return {"success": False, "message": f"Agent with ID {agent_id} not found"}

                
                service_ids = user.service_type.ids if user.service_type else []
                leads = request.env['crm.lead'].sudo().search([
                    ('service_id', 'in', service_ids),
                    ('co_ordinator', '=', user.id),
                    ('agent_id', '=', agent.id)
                ])

                
                total_leads_count = len(leads)
                won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4])  # Stage 4 is 'Won'
                pending_count = len([lead for lead in leads if lead.stage_id.id == 1])  # Stage 1 is 'Pending'
                in_progress_count = len([lead for lead in leads if lead.stage_id.id == 2])  # Stage 2 is 'In Progress'
                on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])  # Stage 3 is 'On Hold'
                rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])  # Stage 5 is 'Rejected'

                
                worksheet.write(row_idx, 0, agent.id) 
                worksheet.write(row_idx, 1, agent.name)  
                # worksheet.write(row_idx, 2, agent.email or '')  
                # worksheet.write(row_idx, 3, agent.phone or '')  
                worksheet.write(row_idx, 2, total_leads_count)  
                worksheet.write(row_idx, 3, won_leads_count)   
                worksheet.write(row_idx, 4, pending_count)  
                worksheet.write(row_idx, 5, in_progress_count)   
                worksheet.write(row_idx, 6, on_hold_count)   
                worksheet.write(row_idx, 7, rejected_count)  

                row_idx += 1   

           
            workbook.close()
 
            output.seek(0)
            file_data = base64.b64encode(output.read()).decode('utf-8')

            return {
                'file_data': file_data,
                'filename': 'multi_agent_lead_report.xlsx',
            }



    @http.route('/api/co_ordinator/agent/referral_data/export', auth="public", type="json", methods=["POST"], cors="*")
    def user_referral_export(self, user_id=None, token=None, lead_ids=None, **kwargs):
        if not token:
            return {"success": False, "message": "Token is missing"}

 
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if not user:
            return {"success": False, "message": "User not found"}

        if not user.role or user.role != 'coordinate':
            return {"success": False, "message": "User does not have the 'coordinate' role"}
 
        if not lead_ids:
            return {"success": False, "message": "Lead IDs are missing"}
 
        leads = request.env['crm.lead'].sudo().search([('id', 'in', lead_ids)])

        if not leads:
            return {"success": False, "message": "No leads found with the provided IDs"}

        
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Lead Report")

       
        worksheet.write(0, 0, 'Lead ID')
        worksheet.write(0, 1, 'Partner Name')
        # worksheet.write(0, 2, 'Partner Email')
        # worksheet.write(0, 3, 'Phone')
        # worksheet.write(0, 4, 'Description')
        # worksheet.write(0, 5, 'Priority')
        worksheet.write(0, 2, 'Service Name')
        worksheet.write(0, 3, 'Status')
        worksheet.write(0, 4, 'Agent Name')
        # worksheet.write(0, 9, 'Message')
        worksheet.write(0, 5, 'Expected Budget')
        # worksheet.write(0, 11, 'Commission Amount')
        # worksheet.write(0, 12, 'Deal Done')
 
        row_idx = 1   

      
        for lead in leads:
           
            worksheet.write(row_idx, 0, lead.id)
            worksheet.write(row_idx, 1, lead.partner_id.name if lead.partner_id else '')
            # worksheet.write(row_idx, 2, lead.partner_id.email if lead.partner_id else '')
            # worksheet.write(row_idx, 3, lead.phone)
            # worksheet.write(row_idx, 4, lead.description)
            # worksheet.write(row_idx, 5, lead.priority)
            worksheet.write(row_idx, 2, lead.service_id.name if lead.service_id else '')
            worksheet.write(row_idx, 3, lead.stage_id.name if lead.stage_id else '')
            worksheet.write(row_idx, 4, lead.agent_id.name if lead.agent_id else 'Not Assigned')
            # worksheet.write(row_idx, 9, lead.message)
            worksheet.write(row_idx, 5, lead.expected_budget)
            # worksheet.write(row_idx, 11, lead.commission_amount)
            # worksheet.write(row_idx, 12, lead.deal_done)
 
            row_idx += 1   

         
        workbook.close()

         
        output.seek(0)
        file_data = base64.b64encode(output.read()).decode('utf-8')

        return {
            'file_data': file_data,
            'filename': 'lead_report.xlsx',
        }



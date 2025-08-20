import io
import base64
from odoo import http
from odoo.http import request
import xlsxwriter

class CrmLeadExportController(http.Controller):

    @http.route('/crm_lead/export_to_excel', type='json', auth='public', methods=['POST'], csrf=False,cors='*')
    def export_to_excel(self, **kwargs):
        lead_ids = kwargs.get('lead_ids', [])
        fields = kwargs.get('fields', [])
        start_date = kwargs.get('start_date', None)
        end_date = kwargs.get('end_date', None)
        
        if not lead_ids or not fields:
            return {'error': 'Invalid input data'}

        # Fetch the crm.lead records using sudo() and search()
        if start_date and end_date:
            leads = request.env['crm.lead'].sudo().search([('id', 'in', lead_ids),('create_date', '>=', start_date),('create_date', '<=', end_date)])
        else:
            leads = request.env['crm.lead'].sudo().search([('id', 'in', lead_ids)])
        
        if not leads:
            return {'error': 'No leads found'}

        # Create an in-memory output file for the Excel file
        output = io.BytesIO()

        # Create an Excel writer object
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("CRM Leads")

        # Write the header row (field names)
        header_row = fields
        for col, field in enumerate(header_row):
            worksheet.write(0, col, field)

        # Write the data rows
        for row_idx, lead in enumerate(leads, start=1):
            for col_idx, field in enumerate(fields):
                value = getattr(lead, field, '')
                worksheet.write(row_idx, col_idx, value)

        # Save the workbook
        workbook.close()

        # Ensure the pointer is at the beginning of the file before reading
        output.seek(0)

        # Encode the content to base64
        file_data = base64.b64encode(output.read()).decode('utf-8')


        return {
            'file_data': file_data,
            'filename': 'crm_leads_export.xlsx',
        }
    


    @http.route('/crm_lead/commission', type='json', auth='public', methods=['POST'], csrf=False,cors='*')
    def report_commission(self,start_date = None, end_date = None, user_id = None,lead_ids = None, **kwargs):
        
        fields = ['id','lead_name','commission']
        leads = request.env['ref.statement'].sudo().search([('user_id.id', '=', user_id),('create_date', '>=', start_date),('create_date', '<=', end_date),('lead_id.id','in', lead_ids)])

        if not leads:
            return {'error': 'No leads found'}

         
        output = io.BytesIO()

       
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("CRM Leads")

        
        header_row = fields
        for col, field in enumerate(header_row):
            worksheet.write(0, col, field)

        
        for row_idx, lead in enumerate(leads, start=1):
            for col_idx, field in enumerate(fields):
                value = getattr(lead, field, '')
                worksheet.write(row_idx, col_idx, value)

      
        workbook.close()

      
        output.seek(0)

        
        file_data = base64.b64encode(output.read()).decode('utf-8')

         


        return {
            'file_data': file_data,
            'filename': 'crm_leads_export.xlsx',
        }


    
    @http.route('/crm_lead/all_data', type='json', auth='public', methods=['POST'], csrf=False,cors='*')
    def crm_all_data(self, **kwargs):

        referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
        comapany_id = int(referral_comapany_id)
        company_instance = request.env['res.company'].sudo().browse(comapany_id)
        leads = request.env['crm.lead'].sudo().search([('company_id','=',company_instance.id)])

        # Read all fields for the leads
        leads_data = leads.read()

        # Return the full data
        return leads_data
    
    
    
    @http.route('/api/user/bill_history/export', auth="public", type="json", methods=["POST"], cors="*")
    def user_bill_history_export(self, user_id=None, token=None, **kwargs):
       
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if not user.id:
            return {"success": False, "message": "User not found"}

        if not user.token == token:
            return {"success": False, "message": "Invalid token"}

        
        bill_history = request.env['account.move'].sudo().search([('partner_id', '=', user.partner_id.id), ('move_type', '=', 'in_invoice')])

        if not bill_history:
            return {"success": False, "message": "No bill history found"}

        
        output = io.BytesIO()

        
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Bill History")

       
        header_row = ['ID', 'Bill Date', 'Payment Date', 'Price', 'Status']
        for col, field in enumerate(header_row):
            worksheet.write(0, col, field)

         
        for row_idx, bill in enumerate(bill_history, start=1):
            worksheet.write(row_idx, 0, bill.id)
            worksheet.write(row_idx, 1, bill.invoice_date.strftime('%Y-%m-%d') if bill.invoice_date else '')

          
            payment_date = ''
            payments = request.env['account.payment'].sudo().search([('move_id', '=', bill.id)], limit=1)
            if payments:
                payment_date = payments[0].payment_date.strftime('%Y-%m-%d') if payments[0].payment_date else ''
            
            worksheet.write(row_idx, 2, payment_date)

            worksheet.write(row_idx, 3, bill.amount_total)
            worksheet.write(row_idx, 4, bill.state)

         
        workbook.close()

        
        output.seek(0)

       
        file_data = base64.b64encode(output.read()).decode('utf-8')

        
        return {
            'file_data': file_data,
            'filename': 'user_bill_history_export.xlsx',
        }


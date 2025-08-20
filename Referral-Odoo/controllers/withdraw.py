from odoo import http
from odoo.http import request
import random
import string
from datetime import datetime, timedelta

class CommWithdraw(http.Controller):
    @http.route('/api/ref/withdraw_able', auth="public",methods=['POST'], type="json", cors="*")
    def ref_withdraw_able(self, user_id=None, token=None, date=None):
        users = request.env['res.users'].sudo().search([('id', '=', user_id)],limit=1)

        if users.id:
            if not users.token == token:               
                return {"success": False, "message": "Invalid token"}

            start_date = datetime.strptime(date, "%Y-%m-%d")

            # Calculate 10 days before the start date
            date_10_days_before = start_date - timedelta(days=1)

            comm = 0

            for user in users.statement_ids:
                if user.create_date.date() <= date_10_days_before.date():
                    comm +=user.commission

            able_comm = users.total_withdraw - comm
            return {"success": True, "able_comm": able_comm ,"total_pending": users.total_pending}
        
        

    @http.route('/api/res_user/store_bank_details', auth="public", type="json", methods=["POST"], cors="*")
    def store_bank_details(self,user_id =None,token =None,bank_name=None,account_name=None,iban=None,ifsc_code=None ,swift_bic_code=None,account_type=None,account_holder_name=None):
       
    
         
        if not all([bank_name, account_name, iban, ifsc_code, swift_bic_code, account_type, account_holder_name]):
            return {'status': 'error', 'message': 'Missing required fields'}

         
        user = request.env['res.users'].sudo().search([('id', '=', user_id), ('token', '=', token)], limit=1)
        if not user:
            return {'status': 'error', 'message': 'Invalid user or token'}
 
        user.write({
            'bank_name': bank_name,
            'account_name': account_name,
            'iban': iban,
            'ifsc_code':ifsc_code,
            'swift_bic_code': swift_bic_code,
            'account_type': account_type,
            'account_holder_name': account_holder_name
        })

        return {'status': 'success', 'message': 'Bank details saved successfully'}

    

    @http.route('/api/res_user/get_bank_details', auth="public", type="json", methods=["POST"], cors="*")
    def get_bank_details(self,user_id =None,token =None):
         
        
        user = request.env['res.users'].sudo().search([('id', '=', user_id), ('token', '=', token)], limit=1)
        if not user:
            return {'status': 'error', 'message': 'Invalid user or token'}

         
        bank_details = {
            'bank_name': user.bank_name if user.bank_name else "",
            'account_name': user.account_name if user.account_name else "",
            'iban': user.iban if user.iban else "",
            'ifsc_code': user.ifsc_code if user.ifsc_code else "",
            'swift_bic_code': user.swift_bic_code if user.swift_bic_code else "",
            'account_type': user.account_type if user.account_type else "",
            'account_holder_name': user.account_holder_name if user.account_holder_name else ""
        }

        return {'status': 'success', 'message': 'Bank details fetched successfully', 'data': bank_details}



    @http.route('/api/user/bill', auth="public", type="json", methods=["POST"], cors="*")
    def user_bill(self,user_id =None,token =None,date=None,price=None,note=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if user.id:
            if not user.token == token:                
                return {"success": False, "message": "Invalid token"}

            start_date = datetime.strptime(date, "%Y-%m-%d")

            # Calculate 10 days before the start date
            date_days_before = start_date - timedelta(days=1)

            comm = 0

            for state in user.statement_ids:
                if state.create_date.date() <= date_days_before.date():
                    comm +=state.commission

            able_comm = comm - user.total_withdraw

            if price <= able_comm:

                referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
                comapany_id = int(referral_comapany_id)
                company_instance = request.env['res.company'].sudo().browse(comapany_id)

                bill = request.env['account.move'].sudo().create({
                    "partner_id" : user.partner_id.id,
                    "move_type": "in_invoice",
                    "invoice_date" : date,
                    "company_id" : company_instance.id,
                    "narration" : note,
                    'invoice_line_ids': [(0, 0, {
                        'price_unit': price,
                        'name' : f"{user.partner_id.name} - {date}"
                    })],
                })
                if bill.id:
                    return {'status': True,'message': 'Vendor Bill created successfully','invoice_id': bill.id,}
                else:
                    return {'status': False,'message': 'something worng'}
            else:
                return {'status': False, 'message': 'your commission is lock'}

            
        else:
            return {"success": False, "message": "user Not found"}



    @http.route('/api/user/bill_history', auth="public", type="json", methods=["POST"], cors="*")
    def user_bill_history(self,user_id =None,token =None,date=None,price=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        history = []
        payment_date =[]
        if user.id:
            if not user.token == token:
                return {"success": False, "message": "Invalid token"}

            bill_history = request.env['account.move'].sudo().search([('partner_id','=',user.partner_id.id),("move_type","=","in_invoice")])
            
            for bill in bill_history:
                bb = ""
                demo = bill.invoice_payments_widget
                if demo:
                    for demo_date in demo['content']:
                        bb = demo_date['date']

                history.append({"id": bill.highest_name,
                "bill_date": bill.invoice_date,
                "payment_date": bill.date,
                "price": bill.amount_total,
                "staus": bill.state,
                "date": bb
                })

            return history
        else:
            return{"success": False, "message": "user Not found"}




    



        
import io
import base64
import xlsxwriter
from odoo import http
from odoo.http import request
from odoo import http ,fields
from datetime import datetime, timedelta
from collections import Counter

class AgentReportController(http.Controller):
    @http.route('/api/agent/referral_data_export', auth="public", type="json", methods=["POST"], cors="*")
    def user_referral_export_agent(self, user_id=None, token=None, lead_ids=None, **kwargs):
        if not token:
            return {"success": False, "message": "Token is missing"}

 
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if not user:
            return {"success": False, "message": "User not found"}

        if not user.role or user.role != 'agent':
            return {"success": False, "message": "User does not have the 'agent' role"}
 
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
        worksheet.write(0, 2, 'Description')
        worksheet.write(0, 3, 'Priority')
        worksheet.write(0, 4, 'Service Name')
        worksheet.write(0, 5, 'Status')
        worksheet.write(0, 6, 'Agent Name')
        worksheet.write(0, 7, 'Message')
        worksheet.write(0, 8, 'Expected Budget')
        worksheet.write(0, 9, 'Commission Amount')
        worksheet.write(0, 10, 'Deal Done')
  
        row_idx = 1   

      
        for lead in leads:
           
            worksheet.write(row_idx, 0, lead.id)
            worksheet.write(row_idx, 1, lead.partner_id.name if lead.partner_id else '')
            # worksheet.write(row_idx, 2, lead.partner_id.email if lead.partner_id else '')
            # worksheet.write(row_idx, 3, lead.phone)
            worksheet.write(row_idx, 2, lead.description)
            worksheet.write(row_idx, 3, lead.priority)
            worksheet.write(row_idx, 4, lead.service_id.name if lead.service_id else '')
            worksheet.write(row_idx, 5, lead.stage_id.name if lead.stage_id else '')
            worksheet.write(row_idx, 6, lead.agent_id.name if lead.agent_id else 'Not Assigned')
            worksheet.write(row_idx, 7, lead.message)
            worksheet.write(row_idx, 8, lead.expected_budget)
            worksheet.write(row_idx, 9, lead.commission_amount)
            worksheet.write(row_idx, 10, lead.deal_done)
 
            row_idx += 1   

         
        workbook.close()

         
        output.seek(0)
        file_data = base64.b64encode(output.read()).decode('utf-8')

        return {
            'file_data': file_data,
            'filename': 'agent_lead_report.xlsx',
        }


    def fetch_agent_count(self,orders,user_id,service_id):
        
        service_fetch = request.env['service.service'].sudo().search([('id', '=', service_id)],limit=1)
        users = request.env['res.users'].sudo().search([('id', '=', user_id)],limit=1)
        
        total_commission_amount = 0
        
        leads_data = []

        for user in users:
            for comm in user.statement_ids:
                if service_fetch.name == comm.service_name:
                    total_commission_amount += comm.commission

        leads = orders
        
        leads_count = len(leads)
        won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4])  
        pending_count = len([lead for lead in leads if lead.stage_id.id == 1])  
        in_progress_count = len([lead for lead in leads if lead.stage_id.id == 2])  
        on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])  
        rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])  
        conversion_rate = (won_leads_count / leads_count) * 100 if won_leads_count > 0 or rejected_count > 0 else 0   
        completed_percentage = (won_leads_count / leads_count) * 100 if leads_count > 0 else 0
        pending_percentage = (pending_count / leads_count) * 100 if leads_count > 0 else 0
        in_progress_percentage = (in_progress_count / leads_count) * 100 if leads_count > 0 else 0
        on_hold_percentage = (on_hold_count / leads_count) * 100 if leads_count > 0 else 0
        rejected_percentage = (rejected_count / leads_count) * 100 if leads_count > 0 else 0


        
        return {
                "total_count": leads_count,
                "conversion_rate": conversion_rate,
                "won_count": won_leads_count,
                "not_started_count":pending_count,
                "in_progress_count":in_progress_count,
                "not_assigned_count":on_hold_count,
                "lost_count":rejected_count,
                "total_earnings":total_commission_amount if service_id else users.total_commission,
                "pending_payment":users.total_pending,
                "withdrawal_payment":users.total_withdraw,  
                "not_started_percentage": pending_percentage,
                "in_progress_percentage": in_progress_percentage,
                "not_assigned_percentage": on_hold_percentage,
                "lost_percentage": rejected_percentage,
                "won_percentage": completed_percentage
            }
    

    @http.route('/api/dashboard/agent', type='json', auth="public", csrf=False, cors='*')
    def dashboard_agent(self, filter='days', limit=6, start_date=None, end_date=None,user_id=None, token=None,service_id=None):
        agent = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if agent.id:
            if not agent.token == token:                
                return {"success": False, "message": "Invalid token"}
        else:
            return {"success": False, "message": "user Not found"}
        
        result = {}
        today = fields.Date.today()
        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today
        current_date = start_date
        if service_id:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("agent_id",'=',user_id),("service_id","=",service_id)])
        else:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("agent_id",'=',user_id)])
        count_data = self.fetch_agent_count(orders,agent.id,service_id) 
        
        
         
        
        result_skeleton = {
            "all": 0.0,
            "website": 0.0,
            "manual": [],
            "amazon": 0.0,
            "noon": 0.0,
        }
        def _push_data(result,order):
            if order.stage_id.id == 4:
                result[order_date]['all'] += (int(order.expected_budget)/100) * order.commission_percentage_agent
                result[order_date]['website'] += 1
                # datas = []
                # for ser in referral_partner.service_type:
                #     datas.append({
                #         "service_name" : ser.name,
                #         "earn" : 0
                #     })
                # for data in datas:
                #     if data['service_name'] == order.service_id.name:
                #         data['earn'] += (int(order.expected_budget)/100) * order.commission_percentage

                # result[order_date]['manual'] = datas

        if filter == "days":
            while current_date <= end_date:
                result[current_date] = result_skeleton.copy()
                current_date += timedelta(days=1)
            for order in orders:
                order_date = order.create_date.date()
                if order_date in [i for i in result]:
                    _push_data(result,order)
        if filter == 'weeks':
            while current_date <= end_date:
                result[current_date.strftime('%Y-%U')] = result_skeleton.copy()
                current_date += timedelta(weeks=1)
            for order in orders:
                order_date = order.create_date.strftime('%Y-%U')
                if order_date in  [i for i in result]:
                    _push_data(result,order)
        if filter == "months":
            current_date = start_date.replace(day=1)
            while current_date <= end_date:
                result[current_date.strftime('%Y-%b')] = result_skeleton.copy()
                current_date = (current_date.replace(day=28) + timedelta(days=4)).replace(day=1)
            for order in orders:
                order_date = order.create_date.strftime('%Y-%b')
                if order_date in [i for i in result]:
                    _push_data(result,order)
        if filter == "years":
            result = {}
            current_year = start_date.year
            end_year = end_date.year
            for year in range(current_year, end_year + 1):
                result[str(year)] = result_skeleton.copy()
            for order in orders:
                order_date = order.create_date.strftime('%Y')
                if order_date in [i for i in result]:
                    _push_data(result,order)

        date_data = []
        data_for_all = []
        data_for_website = []
        data_for_manual = []
        data_for_amazon = []
        data_for_noon = []

        items = sorted(result.items()) if filter != "months" else  sorted(result.items(), key=lambda x: datetime.strptime(x[0], "%Y-%b"))
        for date,amount in items:
            date_data.append(date)
            data_for_all.append(round(amount['all'], 2))
            data_for_website.append(round(amount['website'], 2))
            data_for_manual.append(amount['manual'])
            data_for_amazon.append(round(amount['amazon'], 2))
            data_for_noon.append(round(amount['noon'], 2))

        data = {
            **
            {
            "date_data":date_data,
            "data_for_all":data_for_all,
            "data_for_website":data_for_website,
            "data_for_manual":data_for_manual,
            "data_for_amazon":data_for_amazon,
            "data_for_noon":data_for_noon,
            
        }
        ,**count_data
        }

        return data



    @http.route('/dashboard/agent/stack', type='json', auth="public", csrf=False, cors='*')
    def all_category_data(self,start_date =None,end_date=None,user_id=None, token=None,service_id=None,filter='days'):
        today = fields.Date.today()
        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today
        current_date = start_date
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        services = []
        months = []


        def _push_datas(months):
            service_type = users.service_type
            if service_id:
                service_type = request.env['service.service'].sudo().search([('id', '=', service_id)], limit=1)
            for cat in service_type:
                data = []
                ref_count = []
                for count in months:           

                    leads = request.env['crm.lead'].sudo().search([("agent_id",'=',user_id),("service_id","=",cat.id),('stage_id','=',4)])

                    total = 0
                    cccount = 0

                    for lead in leads:
                        if filter == "days":
                            if lead.create_date.date() == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage_agent
                                cccount += 1
                        if filter == 'weeks':
                            if lead.create_date.strftime('%Y-%U') == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage_agent
                                cccount += 1
                        if filter == "months":
                            if lead.create_date.strftime('%Y-%b') == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage_agent
                                cccount += 1
                        if filter == "years":
                            vv = f"{lead.create_date.year}"
                            if vv == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage_agent
                                cccount += 1

                    ref_count.append(cccount)
                    data.append(total)
                services.append({
                    "name":cat.name,
                    "data":data,
                    "ref_count" : ref_count
                })

        if filter == "days":
            while current_date <= end_date:
                months.append(current_date)
                current_date += timedelta(days=1)
            _push_datas(months)
        if filter == 'weeks':
            while current_date <= end_date:
                months.append(current_date.strftime('%Y-%U'))
                current_date += timedelta(weeks=1)
            _push_datas(months)

        if filter == "months":
            current_date = start_date.replace(day=1)
            while current_date <= end_date:
                months.append(current_date.strftime('%Y-%b'))
                current_date = (current_date.replace(day=28) + timedelta(days=4)).replace(day=1)
            _push_datas(months)

        if filter == "years":
            current_year = start_date.year
            end_year = end_date.year
            for year in range(current_year, end_year + 1):
                months.append(str(year))
            _push_datas(months)

        
        return {
            "months":months,"services":services
        }



    @http.route('/api/agent/profile', type='json', auth="public", csrf=False, cors='*')
    def fetch_agent_profile_data(self, user_id=None, token=None):
  
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if not users:
            return {"success": False, "message": "User not found"}

    
        leads = request.env['crm.lead'].sudo().search([
            ('agent_id', '=', user_id),
            ('stage_id.id', 'in', [1, 2, 3, 4, 5]),
        ])

        if not leads:
            return {"success": False, "message": "No leads found for the given referral partner"}

  
        stage_counts = Counter(lead.stage_id.id for lead in leads if lead.stage_id.id in [1, 2, 3, 4, 5])

 
        total_count = sum(stage_counts.values())

       
        won_leads_count = stage_counts.get(4, 0)   
        rejected_count = stage_counts.get(5, 0)  

 
        total_commission = users.total_commission if hasattr(users, 'total_commission') else 0

        return {
            "total_count": total_count,
            "won_count": won_leads_count,
            "lost_count": rejected_count,
            "total_earnings": total_commission,
        }


    @http.route('/api/agent/notification', auth="public", type="json", methods=["POST"], cors="*")
    def agent_notification(self, user_id=None, token=None, start_date=None, end_date=None):
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users.id:
            if not users.token == token:                
                return {"success": False, "message": "Invalid token"}

            leads = request.env['crm.lead'].sudo().search([("agent_id", "=", users.id),('stage_id','=',1)])
            today = datetime.now()

            notify = []
            for lead in leads:
                name = f"New referral {lead.partner_id.name} received"
                for message in lead.all_feedback:
                    custom_msg = f"{name} - {message.feedback}"

                notify.append({
                    "id" : lead.id,
                    "record": "referral",
                    "description" : name,
                    "service_name" : lead.service_id.name,
                    # "date": lead.create_date,
                    "date": message.create_date,
                   
                   
                   
                   
                    "task_date" : lead.create_date + timedelta(days=1),
                    "time_diff" : (lead.create_date + timedelta(days=1)) - today,
                    "read" : True
                })

            # ref_partners = request.env['res.users'].sudo().search([('role','=','referral_partner'),("service_type","in",users.service_type.ids)])
            # for ref_partner in ref_partners:
            #     invalid = ref_partner.user_doc_ids.mapped('is_validated')
            #     if False in invalid:
            #         name = f"{ref_partner.name} - New referral partner created please check document and validate."

            #         notify.append({
            #             "id" : ref_partner.id,
            #             "record": "referral_partner",
            #             "description" : name,
            #             "service_name" : [ ser.name for ser in ref_partner.service_type],
            #             "date": ref_partner.create_date,
            #             "task_date" : ref_partner.create_date + timedelta(days=1),
            #             "time_diff" : (ref_partner.create_date + timedelta(days=1)) - today,
            #             "read" : True
            #         })

            sorted_data = sorted(notify, key=lambda x: x['date'], reverse=True)

            return sorted_data
        else:
            return {"success": False, "message": "user Not found"}

   
     

   
    @http.route('/crm_lead/agent/commission_export', type='json', auth='public', methods=['POST'], csrf=False,cors='*')
    def report_commission_agent(self,start_date = None, end_date = None, user_id = None,lead_ids = None, **kwargs):
        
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
            'filename': 'agent_crm_leads_export.xlsx',
        }




    @http.route('/api/agent/referral/fetch_all_data', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_referrals_count_agent_data(self, user_id=None, token=None, start_date=None, end_date=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

        users = request.env['res.users'].sudo().search([('id', '=', user_id)])
        if not users:
            return {"success": False, "message": f"User with ID {user_id} not found or inactive"}

        today = fields.Date.today()
        user_name = users.name if users else None
        data = [('agent_id.name', '=', user_name)]  
        if start_date:
           start_date = fields.Date.from_string(start_date)
           data.append(('date_closed', '>=', start_date))
    
        if end_date:
           end_date = fields.Date.from_string(end_date)
           data.append(('date_closed', '<=', end_date))

        
        
        leads = request.env['crm.lead'].sudo().search((data + [('stage_id.id', '=', 4)])
        )

        if not leads:
            return {"success": False, "message": "No leads found for the given agent"}

        leads_count = len(leads)
        won_leads_count = leads_count  

        completed_percentage = (won_leads_count / leads_count) * 100 if leads_count > 0 else 0

        leads_data = []
        for lead in leads:
             
            lead_data = {
                "id": lead.id,
                "phone": lead.phone,
                "partner_name": lead.partner_id.name if lead.partner_id else '',
                "partner_email": lead.partner_id.email if lead.partner_id else '',
                "service_id": lead.service_id.id if lead.service_id else None,
                "service_name": lead.service_id.name if lead.service_id else '',
                "agent_name":lead.agent_id.name if lead.agent_id else "Not Assigned",              
                "expected_budget": lead.expected_budget,
                "created_date": lead.create_date,
                "referral_partner": lead.referral_partner.name if lead.referral_partner else None,
                "commission_amount": (int(lead.expected_budget)/100) * lead.commission_percentage_agent,
                "commission_percentage": lead.commission_percentage_agent,
                "won_date" : lead.date_closed,
                # "status" : True if lead.date_closed.date() <= (today - timedelta(days=1)) else False,
                # "unlock_date" : lead.date_closed + timedelta(days=1)
            }
            leads_data.append(lead_data)

        return {
            "success": True,
            "data": 
                {
                    "leads": leads_data  
                }
            
        }



    @http.route('/api/agent/service_comm', auth="public", type="json", methods=["POST"], cors="*")
    def api_agent_service_comm(self, user_id=None, token=None,start_date=None, end_date=None,service_id = None,filter='days'):
        today = fields.Date.today()
        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today
        current_date = start_date
        user = request.env['res.users'].sudo().search([('id', '=', user_id)],limit=1)

        if user.id:
            if user.token != token:
                return {"success": False, "message": "Invalid Token"}
            service_comm = []

            if service_id:
                leads = request.env['crm.lead'].sudo().search([('stage_id.id', '=', 4),('agent_id','=',user.id),('service_id','=',service_id),('create_date', '>=', start_date),('create_date', '<=', end_date)])
                fetch_service = request.env['service.service'].sudo().search([('id', '=', service_id)],limit=1)
                single_service_comm = 0
                for lead in leads:
                    single_service_comm += (int(lead.expected_budget)/100) * lead.commission_percentage_agent
                    
                service_comm.append({
                    "service_name" : fetch_service.name,
                    "commission" : single_service_comm
                })
            else:
                for ser in user.service_type:
                    single_service_comm = 0
                    leads = request.env['crm.lead'].sudo().search([('stage_id.id', '=', 4),('agent_id','=',user.id),('service_id','=',ser.id),('create_date', '>=', start_date),('create_date', '<=', end_date)])
                    for lead in leads:
                        single_service_comm += (int(lead.expected_budget)/100) * lead.commission_percentage_agent
                    service_comm.append({
                        "service_name" : ser.name,
                        "commission" : single_service_comm
                    })

            return {"success": True, "message": service_comm}

            
        else:
            return {"success": False, "message": "user not found"}


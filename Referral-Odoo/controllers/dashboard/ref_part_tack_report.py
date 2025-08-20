from odoo import http
from odoo.http import request
from datetime import datetime, timedelta
import calendar



class ReferralPartnerTackReportController(http.Controller):
   
   
    @http.route('/api/referral/all_fetch_periodwises', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_referrals_periodwises(self, user_id=None, token=None, filter_type=None, start_date=None, end_date=None):
     if not token:
        return {"success": False, "message": "Token is missing"}

     users = request.env['res.users'].sudo().search([('id', '=', user_id)])
     if not users:
        return {"success": False, "message": f"User with ID {user_id} not found or inactive"}

     user_name = users.name if users else None
     data = [('referral_partner', '=', user_name)]
     today = datetime.today()
     start_date_obj = None
     end_date_obj = today

     if not start_date_obj and not end_date_obj and filter_type != "day":
        return {"success": False, "message": "Please select both start date and end date."}

     if start_date and end_date:
        try:
            start_date_obj = datetime.strptime(start_date, "%Y-%m-%d")
            end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            return {"success": False, "message": "Invalid date format. Use YYYY-MM-DD."}

     if not start_date_obj and not end_date_obj:
        if filter_type == "week":
            start_date_obj = today - timedelta(days=today.weekday())
            end_date_obj = start_date_obj + timedelta(days=6)
        elif filter_type == "month":
            start_date_obj = today.replace(day=1)
            end_date_obj = today.replace(day=calendar.monthrange(today.year, today.month)[1])
        elif filter_type == "quarter":
            current_month = today.month
            if current_month in [1, 2, 3]:
                start_date_obj = today.replace(month=1, day=1)
                end_date_obj = today.replace(month=3, day=31)
            elif current_month in [4, 5, 6]:
                start_date_obj = today.replace(month=4, day=1)
                end_date_obj = today.replace(month=6, day=30)
            elif current_month in [7, 8, 9]:
                start_date_obj = today.replace(month=7, day=1)
                end_date_obj = today.replace(month=9, day=30)
            else:
                start_date_obj = today.replace(month=10, day=1)
                end_date_obj = today.replace(month=12, day=31)
        elif filter_type == "year":
            start_date_obj = today.replace(month=1, day=1)
            end_date_obj = today.replace(month=12, day=31)
        elif filter_type == "day":
            start_date_obj = today
            end_date_obj = today

     if start_date_obj and end_date_obj:
        data.append(('create_date', '>=', start_date_obj))
        data.append(('create_date', '<=', end_date_obj))

     leads = request.env['crm.lead'].sudo().search(data)
    
     leads_count = 0
     if filter_type == "day":
        daywise_leads = {}
        for lead in leads:
            lead_day = lead.create_date.date()
            if lead_day not in daywise_leads:
                daywise_leads[lead_day] = 0 
            daywise_leads[lead_day] += 1  
        
       
        leads_data = [{"date": day, "lead_count": count} for day, count in daywise_leads.items()]
     else:
        leads_count = len(leads)
        leads_data = [{"lead_count": leads_count}]

     return {
        "success": True,
        "data": leads_data
        
    }
     
    @http.route('/api/referral/referral_data_service', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_data_referrals_service(self, user_id=None, token=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

        leads_data = []
        leads_data_counts = {}

        if user_id:
            users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
            if not users:
                return {"success": False, "message": "User not found"}

            for user in users:
                for service in user.service_type:
                    leads_data.append(service.id)

            
            leads = request.env['crm.lead'].sudo().search([('service_id.id', 'in', leads_data)])

            leads_data_data = []

            
            for lead in leads:
                lead_info = {
                    "id": lead.id,
                    "service_id": lead.service_id.name if lead.service_id else None,
                    "created_date": lead.create_date,

                }
                leads_data_data.append(lead_info)
        
                if lead.service_id and lead.service_id.name:
                    service_name = lead.service_id.name
                    if service_name in leads_data_counts:
                        leads_data_counts[service_name] += 1
                    else:
                        leads_data_counts[service_name] = 1
    
            leads_data_formatted = leads_data_counts


            return {
                "success": True,
                "leads_data": leads_data_formatted
                }
     

    @http.route('/api/referral/all_fetch_status', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_status_data(self):
        stages = request.env['crm.stage'].sudo().search([])  
        result = [{'stage_id': stage.id, 'name': stage.name} for stage in stages]
        return result

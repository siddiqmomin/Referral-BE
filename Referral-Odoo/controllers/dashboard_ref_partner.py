from odoo import http ,fields
from odoo.http import request
from datetime import datetime, timedelta
import logging
import uuid 
from collections import Counter

# from .controllers import CsplEccomerceApi
_logger = logging.getLogger(__name__)

class DashboardController(http.Controller):
 
    def fetch_referrals_periodwises_count(self,orders,user_id,service_id):
        

        service_fetch = request.env['service.service'].sudo().search([('id', '=', service_id)],limit=1)
        users = request.env['res.users'].sudo().search([('id', '=', user_id)],limit=1)
        total_commission_amount = 0
        
        leads_data = []

        for user in users:
            for comm in user.statement_ids:
                if service_fetch.name == comm.service_name:
                    total_commission_amount += comm.commission



        
        # for lead in orders:
        #     total_commission_amount += lead.commission_amount or 0
        #     lead_data = {
        #         "commission_amount": lead.commission_amount,
        #     }
        
        # user_name = users.name if users else None
        leads = orders
        # request.env['crm.lead'].sudo().search([('referral_partner', '=', user_name)])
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
        

    @http.route('/api/dashboard/referral_partner', type='json', auth="public", csrf=False, cors='*')
    def sales_line_graph_api(self, filter='days', limit=6, start_date=None, end_date=None,user_id=None, token=None,service_id=None):
        referral_partner = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if referral_partner.id:
            if not referral_partner.token == token:                
                return {"success": False, "message": "Invalid token"}
        else:
            return {"success": False, "message": "user Not found"}
        # count_data = {"aa" :[]}  
        result = {}
        today = fields.Date.today()
        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today
        current_date = start_date
        if service_id:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("referral_partner",'=',user_id),("service_id","=",service_id)])
        else:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("referral_partner",'=',user_id)])
        count_data = self.fetch_referrals_periodwises_count(orders,referral_partner.id,service_id) 
        
        
         
        
        result_skeleton = {
            "all": 0.0,
            "website": 0.0,
            "manual": [],
            "amazon": 0.0,
            "noon": 0.0,
            
            # "all_order_count": 0.0,
            # "website_order_count": 0.0,
            # "manual_order_count": 0.0,
            # "amazon_order_count": 0.0,
            # "noon_order_count": 0.0,
            # "all_order_count": 0.0,
            
            # "all_profit": 0.0,
            # "website_profit": 0.0,
            # "manual_profit": 0.0,
            # "amazon_profit": 0.0,
            # "noon_profit": 0.0,
        }
        def _push_data(result,order):
            if order.stage_id.id == 4:
                result[order_date]['all'] += (int(order.expected_budget)/100) * order.commission_percentage
                result[order_date]['website'] += 1
                datas = []
                for ser in referral_partner.service_type:
                    datas.append({
                        "service_name" : ser.name,
                        "earn" : 0
                    })
                for data in datas:
                    if data['service_name'] == order.service_id.name:
                        data['earn'] += (int(order.expected_budget)/100) * order.commission_percentage

                result[order_date]['manual'] = datas
            # for line in order.order_line:
            #     result[order_date]['all_profit'] += line.price_subtotal - (line.product_id.standard_price * line.product_uom_qty)

            # if order.user_id.id == request.env.ref('cspl_eccomerce_api.site_sale_user').id:
            #     result[order_date]['website'] += order.amount_total
            #     result[order_date]['website_order_count'] += 1
            #     for line in order.order_line:
            #         result[order_date]['website_profit'] += line.price_subtotal - (line.product_id.standard_price * line.product_uom_qty)
            # elif order.amazon_order_ref:
            #     result[order_date]['amazon'] += order.amount_total
            #     result[order_date]['amazon_order_count'] += 1
            #     for line in order.order_line:
            #         result[order_date]['amazon_profit'] += line.price_subtotal - (line.product_id.standard_price * line.product_uom_qty)
            # else:
            #     result[order_date]['manual'] += order.amount_total
            #     result[order_date]['manual_order_count'] += 1
            #     for line in order.order_line:
            #         result[order_date]['manual_profit'] += line.price_subtotal - (line.product_id.standard_price * line.product_uom_qty)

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

        # data_for_all_order_count = []
        # data_for_website_order_count = []
        # data_for_manual_order_count = []
        # data_for_amazon_order_count = []
        # data_for_noon_order_count = []

        # data_for_all_profit = []
        # data_for_website_profit = []
        # data_for_manual_profit = []
        # data_for_amazon_profit = []
        # data_for_noon_profit = []
        items = sorted(result.items()) if filter != "months" else  sorted(result.items(), key=lambda x: datetime.strptime(x[0], "%Y-%b"))
        for date,amount in items:
            date_data.append(date)
            data_for_all.append(round(amount['all'], 2))
            data_for_website.append(round(amount['website'], 2))
            data_for_manual.append(amount['manual'])
            data_for_amazon.append(round(amount['amazon'], 2))
            data_for_noon.append(round(amount['noon'], 2))

            # data_for_all_order_count.append(round(amount['all_order_count'], 2))
            # data_for_website_order_count.append(round(amount['website_order_count'], 2))
            # data_for_manual_order_count.append(round(amount['manual_order_count'], 2))
            # data_for_amazon_order_count.append(round(amount['amazon_order_count'], 2))
            # data_for_noon_order_count.append(round(amount['noon_order_count'], 2))

            # data_for_all_profit.append(round(amount['all_profit'], 2))
            # data_for_website_profit.append(round(amount['website_profit'], 2))
            # data_for_manual_profit.append(round(amount['manual_profit'], 2))
            # data_for_amazon_profit.append(round(amount['amazon_profit'], 2))
            # data_for_noon_profit.append(round(amount['noon_profit'], 2))

        data = {
            **
            {
            "date_data":date_data,
            "data_for_all":data_for_all,
            "data_for_website":data_for_website,
            "data_for_manual":data_for_manual,
            "data_for_amazon":data_for_amazon,
            "data_for_noon":data_for_noon,
            
            # "data_for_all_order_count":data_for_all_order_count,
            # "data_for_website_order_count":data_for_website_order_count,
            # "data_for_manual_order_count":data_for_manual_order_count,
            # "data_for_amazon_order_count":data_for_amazon_order_count,
            # "data_for_noon_order_count":data_for_noon_order_count,
            
            # "data_for_all_profit":data_for_all_profit,
            # "data_for_website_profit":data_for_website_profit,
            # "data_for_manual_profit":data_for_manual_profit,
            # "data_for_amazon_profit":data_for_amazon_profit,
            # "data_for_noon_profit":data_for_noon_profit,
        }
        ,**count_data
        }

        return data
    


    @http.route('/api/referral/all_fetch_data_completed', auth="public", type="json", methods=["POST"], cors="*")
    def fetch_referrals_count_completed(self, user_id=None, token=None, start_date=None, end_date=None):
        if not token:
            return {"success": False, "message": "Token is missing"}

        users = request.env['res.users'].sudo().search([('id', '=', user_id)])
        if not users:
            return {"success": False, "message": f"User with ID {user_id} not found or inactive"}

        today = fields.Date.today()
        user_name = users.name if users else None
        data = [('referral_partner', '=', user_name)]
        if start_date:
           start_date = fields.Date.from_string(start_date)
           data.append(('date_closed', '>=', start_date))
    
        if end_date:
           end_date = fields.Date.from_string(end_date)
           data.append(('date_closed', '<=', end_date))

        
        
        leads = request.env['crm.lead'].sudo().search((data + [('stage_id.id', '=', 4)])
        )

        if not leads:
            return {"success": False, "message": "No leads found for the given referral partner"}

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
                "agent_name":lead.user_id.name if lead.user_id else "Not Assigned",              
                "expected_budget": lead.expected_budget,
                "created_date": lead.create_date,
                "referral_partner": lead.referral_partner.name if lead.referral_partner else None,
                "commission_amount": (int(lead.expected_budget)/100) * lead.commission_percentage,
                "commission_percentage": lead.commission_percentage,
                "won_date" : lead.date_closed,
                "status" : True if lead.date_closed.date() <= (today - timedelta(days=1)) else False,
                "unlock_date" : lead.date_closed + timedelta(days=1)
            }
            leads_data.append(lead_data)

        return {
            "success": True,
            "data": 
                {
                    "leads": leads_data  
                }
            
        }
    


    @http.route('/api/dashboard/show', type='json', auth="public", csrf=False, cors='*')
    def dashboard_show(self,user_id=None, token=None,box_id=None,graph_id=None):
        referral_partner = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if referral_partner.id:
            if not referral_partner.token == token:                
                return {"success": False, "message": "Invalid token"}
        
            return {"success": True,
                    "dashboard_box" : referral_partner.dashboard_box if referral_partner.dashboard_box else [],
                    "dashboard_graph" : referral_partner.dashboard_graph if referral_partner.dashboard_graph else []}

        else:
            return {"success": False, "message": "user Not found"}



    @http.route('/api/dashboard/update', type='json', auth="public", csrf=False, cors='*')
    def dashboard_update(self,user_id=None, token=None,box_id=None,graph_id=None):
        referral_partner = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if referral_partner.id:
            if not referral_partner.token == token:                
                return {"success": False, "message": "Invalid token"}
            
            referral_partner.sudo().write({
                "dashboard_box" : box_id,
                "dashboard_graph" : graph_id
            })
            return {"success": True,
                    "dashboard_box" : referral_partner.dashboard_box if referral_partner.dashboard_box else [],
                    "dashboard_graph" : referral_partner.dashboard_graph if referral_partner.dashboard_graph else []}

        else:
            return {"success": False, "message": "user Not found"}

   
        
    @http.route('/api/referral_partner/profile', type='json', auth="public", csrf=False, cors='*')
    def fetch_referrals_partner_profile_data(self, user_id=None, token=None):
  
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if not users:
            return {"success": False, "message": "User not found"}

    
        leads = request.env['crm.lead'].sudo().search([
            ('referral_partner', '=', user_id),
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
    


    @http.route('/dashboard/refpartner/stack', type='json', auth="public", csrf=False, cors='*')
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

                    leads = request.env['crm.lead'].sudo().search([("referral_partner",'=',user_id),("service_id","=",cat.id),('stage_id','=',4)])

                    total = 0
                    cccount = 0

                    for lead in leads:
                        if filter == "days":
                            if lead.create_date.date() == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage
                                cccount += 1
                        if filter == 'weeks':
                            if lead.create_date.strftime('%Y-%U') == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage
                                cccount += 1
                        if filter == "months":
                            if lead.create_date.strftime('%Y-%b') == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage
                                cccount += 1
                        if filter == "years":
                            vv = f"{lead.create_date.year}"
                            if vv == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage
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



    @http.route('/dashboard/oo', type='json', auth="public", csrf=False, cors='*')
    def all_category_data_ss(self, start_date=None, end_date=None, user_id=None, token=None, service_id=None, filter="months"):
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
                for count in months:           

                    leads = request.env['crm.lead'].sudo().search([("referral_partner",'=',user_id),("service_id","=",cat.id),('stage_id','=',4)])

                    total = 0

                    for lead in leads:
                        if filter == "days":
                            if lead.create_date.date() == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage
                        if filter == 'weeks':
                            if lead.create_date.strftime('%Y-%U') == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage
                        if filter == "months":
                            if lead.create_date.strftime('%Y-%b') == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage
                        if filter == "years":
                            vv = f"{lead.create_date.year}"
                            if vv == count:
                                total += (int(lead.expected_budget)/100) * lead.commission_percentage

                
                    data.append(total)
                services.append({
                    "name":cat.name,
                    "data":data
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

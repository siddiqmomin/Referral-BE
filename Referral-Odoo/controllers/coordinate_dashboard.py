from odoo import http ,fields
from odoo.http import request
from datetime import datetime, timedelta
import logging
import uuid 
from collections import Counter
class DashboardCoordinatorController(http.Controller):
 
    def fetch_coordinate_count(self,orders,user_id,service_id):
        service_fetch = request.env['service.service'].sudo().search([('id', '=', service_id)],limit=1)
        users = request.env['res.users'].sudo().search([('id', '=', user_id)],limit=1)
        if service_id:
            agents_count = request.env['res.users'].sudo().search([
            ('role', '=', 'agent'),
            ('service_type', '=', service_id)])
            
            ref_partner_count = request.env['res.users'].sudo().search([
            ('role', '=', 'referral_partner'),
            ('service_type', '=', service_id),"|",("my_coordinate","=",users.id),("my_coordinate","=",False)])
        else:
            service_type_ids = users.mapped('service_type.id')
            agents_count = request.env['res.users'].sudo().search([
            ('role', '=', 'agent'), 
            ('service_type.id', 'in', service_type_ids)])

            ref_partner_count = request.env['res.users'].sudo().search([
            ('role', '=', 'referral_partner'),
            ('service_type.id', 'in', service_type_ids)])
        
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
        return {"total_count": leads_count,
                "conversion_rate": conversion_rate,
                "won_count": won_leads_count,
                "not_started_count":pending_count,
                "in_progress_count":in_progress_count,
                "not_assigned_count":on_hold_count,
                "lost_count":rejected_count,
                # "total_earnings":total_commission_amount if service_id else users.total_commission,
                # "pending_payment":users.total_pending,
                # "withdrawal_payment":users.total_withdraw,
                "total_referral_partner":len(ref_partner_count),
                "total_agent":len(agents_count),  
                "not_started_percentage": pending_percentage,
                "in_progress_percentage": in_progress_percentage,
                "not_assigned_percentage": on_hold_percentage,
                "lost_percentage": rejected_percentage,
                "won_percentage": completed_percentage
            }


    @http.route('/api/dashboard/coordinate', type='json', auth="public", csrf=False, cors='*')
    def dashboard_coordinate(self, filter='days', limit=6, start_date=None, end_date=None,user_id=None, token=None,service_id=None, agent_id =None):
        coordinate = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if coordinate.id:
            if not coordinate.token == token:                
                return {"success": False, "message": "Invalid token"}
        else:
            return {"success": False, "message": "user Not found"}
        result = {}
        today = fields.Date.today()
        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today
        current_date = start_date
        if service_id and agent_id:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("co_ordinator",'=',user_id),("service_id","=",service_id),('agent_id','=',agent_id)])
        elif agent_id:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("co_ordinator",'=',user_id),('agent_id','=',agent_id)])
        elif service_id:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("co_ordinator",'=',user_id),("service_id","=",service_id)])
        else:
            orders = request.env['crm.lead'].sudo().search([('create_date', '>=', start_date),('create_date', '<=', end_date),("co_ordinator",'=',user_id)])


        count_data = self.fetch_coordinate_count(orders,coordinate.id,service_id) 
        result_skeleton = {
            "all": 0.0,
            "website": 0.0,
            "manual": [],
            # "amazon": 0.0,
            # "noon": 0.0,

        }
        def _push_data(result,order):
            if order.stage_id.id == 4:
                result[order_date]['all'] += (int(order.expected_budget)/100) * order.commission_percentage
                result[order_date]['website'] += 1
                datas = []
                for ser in coordinate.service_type:
                    datas.append({
                        "service_name" : ser.name,
                        "earn" : 0
                    })
                for data in datas:
                    if data['service_name'] == order.service_id.name:
                        data['earn'] += (int(order.expected_budget)/100) * order.commission_percentage

                result[order_date]['manual'] = datas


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
        # data_for_amazon = []
        # data_for_noon = []

        
        items = sorted(result.items()) if filter != "months" else  sorted(result.items(), key=lambda x: datetime.strptime(x[0], "%Y-%b"))
        for date,amount in items:
            date_data.append(date)
            data_for_all.append(round(amount['all'], 2))
            data_for_website.append(round(amount['website'], 2))
            data_for_manual.append(amount['manual'])
            # data_for_amazon.append(round(amount['amazon'], 2))
            # data_for_noon.append(round(amount['noon'], 2))

        data = {
            **
            {
            "date_data":date_data,
            "data_for_all":data_for_all,
            "data_for_website":data_for_website,
            "data_for_manual":data_for_manual,
            # "data_for_amazon":data_for_amazon,
            # "data_for_noon":data_for_noon,
            
        }
        ,**count_data
        }

        return data
    
    @http.route('/api/coordinate/notification', auth="public", type="json", methods=["POST"], cors="*")
    def coordinate_notification(self, user_id=None, token=None, start_date=None, end_date=None):
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users.id:
            if not users.token == token:                
                return {"success": False, "message": "Invalid token"}

            leads = request.env['crm.lead'].sudo().search([("co_ordinator", "in", users.id),("agent_id","=",False)])
            today = datetime.now()

            notify = []
            for lead in leads:
                name = f"{lead.partner_id.name} - New referral created from {lead.referral_partner.name}"
                # for message in lead.all_feedback:
                #     custom_msg = f"{name} - {message.feedback}"

                notify.append({
                    "id" : lead.id,
                    "record": "referral",
                    "description" : name,
                    "service_name" : lead.service_id.name,
                    "service_id" : lead.service_id.id,
                    "date": lead.create_date,
                    "task_date" : lead.create_date + timedelta(days=1),
                    "time_diff" : (lead.create_date + timedelta(days=1)) - today,
                    "read" : True
                })

            ref_partners = request.env['res.users'].sudo().search([('role','=','referral_partner'),("service_type","in",users.service_type.ids)])
            for ref_partner in ref_partners:
                invalid = ref_partner.user_doc_ids.mapped('is_validated')
                if False in invalid:
                    name = f"{ref_partner.name} - New referral partner created please check document and validate."

                    notify.append({
                        "id" : ref_partner.id,
                        "record": "referral_partner",
                        "description" : name,
                        "service_name" : [ ser.name for ser in ref_partner.service_type],
                        "date": ref_partner.create_date,
                        "task_date" : ref_partner.create_date + timedelta(days=1),
                        "time_diff" : (ref_partner.create_date + timedelta(days=1)) - today,
                        "read" : True
                    })

            sorted_data = sorted(notify, key=lambda x: x['date'], reverse=True)

            return sorted_data
        else:
            return {"success": False, "message": "user Not found"}

    
    @http.route('/api/coordinate/notification_partner', auth="public", type="json", methods=["POST"], cors="*")
    def coordinate_notification_partner(self, user_id=None, token=None, start_date=None, end_date=None):
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users.id:
            if not users.token == token:                
                return {"success": False, "message": "Invalid token"}

            leads = request.env['crm.lead'].sudo().search([("co_ordinator", "in", users.id),("agent_id","=",False)])
            today = datetime.now()

            notify = []
            # for lead in leads:
            #     name = f"{lead.partner_id.name} - New referral created from {lead.referral_partner.name}"
            #     # for message in lead.all_feedback:
            #     #     custom_msg = f"{name} - {message.feedback}"

            #     notify.append({
            #         "id" : lead.id,
            #         "record": "referral",
            #         "description" : name,
            #         "service_name" : lead.service_id.name,
            #         "date": lead.create_date,
            #         "task_date" : lead.create_date + timedelta(days=1),
            #         "time_diff" : (lead.create_date + timedelta(days=1)) - today,
            #         "read" : True
            #     })

            ref_partners = request.env['res.users'].sudo().search([('role','=','referral_partner'),("service_type","in",users.service_type.ids)])
            for ref_partner in ref_partners:
                invalid = ref_partner.user_doc_ids.mapped('is_validated')
                if False in invalid:
                    name = f"{ref_partner.name} - New referral partner created please check document and validate."

                    notify.append({
                        "id" : ref_partner.id,
                        "record": "referral_partner",
                        "description" : name,
                        "service_name" : [ ser.name for ser in ref_partner.service_type],
                        "date": ref_partner.create_date,
                        "task_date" : ref_partner.create_date + timedelta(days=1),
                        "time_diff" : (ref_partner.create_date + timedelta(days=1)) - today,
                        "read" : True
                    })

            sorted_data = sorted(notify, key=lambda x: x['date'], reverse=True)

            return sorted_data
        else:
            return {"success": False, "message": "user Not found"}
    
    
    
    @http.route('/api/dashboard/coordinate_agent', type='json', auth="public", csrf=False, cors='*')
    def dashboard_coordinate_agent(self, user_id=None, token=None, box_id=None, graph_id=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if user:
            if not user.token == token:                
                return {"success": False, "message": "Invalid token"}
            
            data = []
            ser_id = [ser.id for ser in user.service_type]  
            agents = request.env['res.users'].sudo().search([('service_type.id', 'in', ser_id), ('role', '=', 'agent')])

            for agent in agents:
                
                service_count = {service.name: 0 for service in agent.service_type}

               
                leads = request.env['crm.lead'].sudo().search([("agent_id", "=", agent.id), ('stage_id', '=', 2)])

              
                for lead in leads:
                    if lead.service_id:
                        service_name = lead.service_id.name
                        if service_name in service_count:
                            service_count[service_name] += 1

                 
                pen_leads = request.env['crm.lead'].sudo().search([("agent_id", "=", agent.id), ('stage_id', '=', 3)])
                pending_ref = len(pen_leads)
                inprogres_ref = len(leads)

                data.append({
                    "id": agent.id,
                    "profile_image": f"/web/image?model=res.image&id={agent.user_image.id}&field=image" if agent.user_image and agent.user_image.image else "",
                    "agent_name": agent.name,
                    "active_ref": inprogres_ref,
                    "pending_ref": pending_ref,
                    "status": agent.working,
                    "service_names": [ser.name for ser in agent.service_type],
                    "active_service_count": service_count   
                })
            
            return {"success": True, "agent_data": data}
        else:
            return {"success": False, "message": "user Not found"}

    
    @http.route('/dashboard/coordinate/stack', type='json', auth="public", csrf=False, cors='*')
    def dashboard_coordinate_stack(self,start_date =None,end_date=None,user_id=None, token=None,service_id=None,filter='days',agent_id =None):
        today = fields.Date.today()
        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today
        current_date = start_date
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        agent = request.env['res.users'].sudo().search([('id', '=', agent_id)], limit=1)

        services = []
        months = []


        def _push_datas(months):
            service_type = users.service_type
            if agent_id:
                user_services = set(users.service_type)
                agent_services = set(agent.service_type)
                
                common_services = user_services.intersection(agent_services)
                
                service_type = list(common_services)
                
            if service_id:
                service_type = request.env['service.service'].sudo().search([('id', '=', service_id)], limit=1)
            for cat in service_type:
                data = []
                ref_count = []
                for count in months: 

                    if agent_id: 
                        leads = request.env['crm.lead'].sudo().search([("co_ordinator",'=',user_id),("service_id","=",cat.id),('stage_id','=',4),('agent_id','=',agent_id)])   
                    else:      
                        leads = request.env['crm.lead'].sudo().search([("co_ordinator",'=',user_id),("service_id","=",cat.id),('stage_id','=',4)])

                    total = 0
                    cccount = 0

                    for lead in leads:
                        if filter == "days":
                            if lead.create_date.date() == count:
                                total += 1
                                # (int(lead.expected_budget)/100) * lead.commission_percentage
                                cccount += 1
                        if filter == 'weeks':
                            if lead.create_date.strftime('%Y-%U') == count:
                                total += 1
                                # (int(lead.expected_budget)/100) * lead.commission_percentage
                                # cccount += 1
                        if filter == "months":
                            if lead.create_date.strftime('%Y-%b') == count:
                                total += 1
                                # (int(lead.expected_budget)/100) * lead.commission_percentage
                                # cccount += 1
                        if filter == "years":
                            vv = f"{lead.create_date.year}"
                            if vv == count:
                                total += 1
                                # (int(lead.expected_budget)/100) * lead.commission_percentage
                                # cccount += 1

                    # ref_count.append(cccount)
                    data.append(total)
                services.append({
                    "name":cat.name,
                    "data":data,
                    # "ref_count" : ref_count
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


    @http.route('/api/coordinator/popup', type='json', auth="public", csrf=False, cors='*')
    def api_coordinator_popup(self,referral_id= None, partner_id =None,user_id =None,token=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if token !=  user.token:
            return {"success": False, "message": "Invalid token"}

        if partner_id:
            ref = request.env['res.users'].sudo().search([('id', '=', partner_id)], limit=1)
            doc_array = []
            reject = ref.user_doc_ids.mapped('is_rejected')
            for doc in ref.user_doc_ids:
                doc_array.append({
                    "doc_id" : doc.id,
                    "doc_name" : doc.doc_name,
                    "status":doc.is_validated,
                    "document" : f"/web/image?model=res.users.docs&id={doc.id}&field=document",
                    "doc_binary" : doc.document
                })
                reasons = doc.reasons
            
            ref_partner_array = {
                "ref_id" : ref.id,
                "name" : ref.name,
                "email" : ref.login,
                "mobile" : ref.mobile,
                "reason_text" : reasons if reasons else '',
                "busines_name" : ref.busines_name,
                "busines_type" : ref.busines_type,
                "document" : doc_array,
                "status":False,
                "reject" : True if True in reject else False
            }

            return {"success": True, "message": ref_partner_array}








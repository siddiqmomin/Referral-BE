from odoo import http ,fields
from odoo.http import request
from datetime import datetime, timedelta
import pytz

class AdminDashboard(http.Controller):


    def fetch_admin_service_dashboard_count(self,orders):
        service_fetch = request.env['service.service'].sudo().search([])
        service_count = {}
        array = []
        for order in orders:
            if order.stage_id.id == 4:
                for service in service_fetch:
                    if order.service_id.slug == service.slug:
                        if service.slug not in service_count:
                            service_count[service.slug] = 0
                        service_count[service.slug] += int(order.expected_budget)

        # for service in service_fetch:
        #     if service.slug in service_count:
        #         array.append({"name": service.name,
        #         "data": service_count[service.slug]})
        # return {"service_count": service_count,"data":array}
        return service_count



    def fetch_admin_dashboard_count(self,orders,agent_id,access_comm):
        

        # service_fetch = request.env['service.service'].sudo().search([('id', '=', service_id)],limit=1)
        users = request.env['res.users'].sudo().search([])
        agent = request.env['res.users'].sudo().search([('id','=',agent_id)])

        # total_commission_amount = 0

        # for user in users:
        #     for comm in user.statement_ids:
        #         if service_fetch.name == comm.service_name:
        #             total_commission_amount += comm.commission

        leads = orders
        # request.env['crm.lead'].sudo().search([('referral_partner', '=', user_name)])
        leads_count = len(leads)
        won_leads_count = len([lead for lead in leads if lead.stage_id.id == 4])  
        pending_count = len([lead for lead in leads if lead.stage_id.id == 1])  
        in_progress_count = len([lead for lead in leads if lead.stage_id.id == 2])  
        on_hold_count = len([lead for lead in leads if lead.stage_id.id == 3])  
        rejected_count = len([lead for lead in leads if lead.stage_id.id == 5])  
        conversion_rate = (won_leads_count / (won_leads_count + rejected_count)) * 100 if won_leads_count > 0 or rejected_count > 0 else 0   
        completed_percentage = (won_leads_count / leads_count) * 100 if leads_count > 0 else 0
        pending_percentage = (pending_count / leads_count) * 100 if leads_count > 0 else 0
        in_progress_percentage = (in_progress_count / leads_count) * 100 if leads_count > 0 else 0
        on_hold_percentage = (on_hold_count / leads_count) * 100 if leads_count > 0 else 0
        rejected_percentage = (rejected_count / leads_count) * 100 if leads_count > 0 else 0

        total_ref_partner = len([user for user in users if user.role == 'referral_partner'])
        total_agent = len([user for user in users if user.role == 'agent'])
        total_coordinate = len([user for user in users if user.role == 'coordinate'])

        return {
                "total_count": leads_count,
                "conversion_rate": conversion_rate,
                "won_count": won_leads_count,
                "not_started_count":pending_count,
                "in_progress_count":in_progress_count,
                "not_assigned_count":on_hold_count,
                "lost_count":rejected_count,  
                "not_started_percentage": pending_percentage,
                "in_progress_percentage": in_progress_percentage,
                "not_assigned_percentage": on_hold_percentage,
                "lost_percentage": rejected_percentage,
                "won_percentage": completed_percentage,
                "total_referral_partner" : total_ref_partner,
                "total_agent" : total_agent,
                "total_coordinate" : total_coordinate,
                "total_earnings":agent.total_commission if access_comm else 'no',
                "pending_payment":agent.total_pending if access_comm else 'no',
                "withdrawal_payment":agent.total_withdraw if access_comm else 'no',
    
            }
    

    @http.route('/api/admin/dashboard', type='json', auth="public", csrf=False, cors='*')
    def admin_dashboard(self, filter='days', limit=6, start_date=None, end_date=None,user_id=None, token=None,service_id=None, agent_id=None, coordinate_id=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if user.id:
            if not user.token == token:                
                return {"success": False, "message": "Invalid token"}
        else:
            return {"success": False, "message": "user Not found"}
        access_comm = False 
        result = {}
        today = fields.Date.today()
        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today
        current_date = start_date
        domain =[('create_date', '>=', start_date),('create_date', '<=', end_date)]
        if service_id and agent_id and coordinate_id:
            domain.append(("service_id","=",service_id))
            domain.append(("agent_id","=",agent_id))
            domain.append(("co_ordinator","in",coordinate_id))
        elif service_id and coordinate_id:
            domain.append(("service_id","=",service_id))
            domain.append(("co_ordinator","in",coordinate_id))
        elif service_id and agent_id:
            domain.append(("service_id","=",service_id))
            domain.append(("agent_id","=",agent_id))
        elif service_id:
            domain.append(("service_id","=",service_id))
        elif agent_id:
            domain.append(("agent_id","=",agent_id))
            access_comm = True
        elif coordinate_id:
            domain.append(("co_ordinator","in",coordinate_id))

        orders = request.env['crm.lead'].sudo().search(domain)

        
        count_data = self.fetch_admin_dashboard_count(orders,agent_id,access_comm)

        service_graph = self.fetch_admin_service_dashboard_count(orders)
        # print(service_graph)
        
        result_skeleton = {
            "profit": 0.0,
            "loss": 0.0,
            "manual": 0.0,
            "amazon": 0.0,
            "noon": 0.0,
            
        }
        def _push_data(result,order):
            if order.stage_id.id == 4:
                result[order_date]['profit'] += int(order.expected_budget)
            if order.stage_id.id == 5:
                result[order_date]['loss'] += int(order.expected_budget)
                # datas = []
                # for ser in user.service_type:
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
        data_for_profit = []
        data_for_loss = []
        data_for_manual = []
        data_for_amazon = []
        data_for_noon = []

        items = sorted(result.items()) if filter != "months" else  sorted(result.items(), key=lambda x: datetime.strptime(x[0], "%Y-%b"))
        for date,amount in items:
            date_data.append(date)
            data_for_profit.append(round(amount['profit'], 2))
            data_for_loss.append(round(amount['loss'], 2))
            data_for_manual.append(amount['manual'])
            data_for_amazon.append(round(amount['amazon'], 2))
            data_for_noon.append(round(amount['noon'], 2))

        data = {
            **
            {
            "date_data":date_data,
            "data_for_profit":data_for_profit,
            "data_for_loss":data_for_loss,
            "data_for_manual":data_for_manual,
            "data_for_amazon":data_for_amazon,
            "data_for_noon":data_for_noon,
           
        }
        ,**count_data,"service_graph":service_graph
        }
        
        return data



    @http.route('/api/admin/notification', type='json', auth="public", csrf=False, cors='*')
    def admin_notification(self, filter='days', limit=6, start_date=None, end_date=None,user_id=None, token=None,service_id=None):
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if users.id:
            if not users.token == token:                
                return {"success": False, "message": "Invalid token"}

            notify = []
            today = datetime.now()
            lead_escalation = request.env['ir.config_parameter'].sudo().get_param('lead_escalation')
            lead_escalation_hour = float(lead_escalation)

            # leads = request.env['crm.lead'].sudo().search([("referral_partner","!=",False),('stage_id.id','=',1)])            
            # for lead in leads:

            #     updated_date = lead.write_date + timedelta(hours=lead_escalation_hour)


            #     if today > updated_date:
            #         if lead.agent_id.name == False:
            #             name = f"{lead.name} - New referral created {lead.create_date - today} but coordinate not assign agent"
            #         else:

            #             name = f"{lead.name} - On this referral agent {lead.agent_id.name} not get action last {today - lead.write_date}"
                    

            #         notify.append({
            #             "id" : lead.id,
            #             "record": "referral",
            #             "description" : name,
            #             "service_name" : lead.service_id.name,
            #             "service_id" : lead.service_id.id,
            #             "date": lead.create_date,
            #             "task_date" : lead.create_date + timedelta(days=1),
            #             "time_diff" : (lead.create_date + timedelta(days=1)) - today,
            #             "write_date" : lead.write_date,
            #             "read" : True
            #         })

            agents = request.env['res.users'].sudo().search([('role','=','referral_partner')])
            for ref_partner in agents:
                invalid = ref_partner.user_doc_ids.mapped('is_validated')
                if False in invalid:

                    today = datetime.now()
                    updated_date = ref_partner.create_date + timedelta(hours=lead_escalation_hour)
                    if today > updated_date:
                        name = f"{ref_partner.name} - This referral partner register {today - updated_date} ago but not any coordinate validate this referral partner"

                        co_ordinator = request.env['res.users'].sudo().search([('role','=','coordinate'),('service_type.id','in',ref_partner.service_type.ids)])

                        notify.append({
                            "id" : ref_partner.id,
                            "record": ref_partner.role,
                            "coordinator_id": co_ordinator.ids,
                            "description" : name,
                            "service_name" : [ ser.name for ser in ref_partner.service_type],
                            "date": ref_partner.create_date,
                            "task_date" : ref_partner.create_date + timedelta(days=1),
                            "time_diff" : today - (ref_partner.create_date + timedelta(days=1)),
                            "read" : True
                        })

            agents = request.env['res.users'].sudo().search(['|',('role','=','agent'),('role','=','coordinate')])
            for ref_partner in agents:
                invalid = ref_partner.user_doc_ids.mapped('is_validated')
                if False in invalid:
                    name = f"{ref_partner.name} - New {ref_partner.role} register please check document and validate."

                    notify.append({
                        "id" : ref_partner.id,
                        "record": ref_partner.role,
                        "description" : name,
                        "service_name" : [ ser.name for ser in ref_partner.service_type],
                        "date": ref_partner.create_date,
                        "task_date" : ref_partner.create_date + timedelta(days=1),
                        "time_diff" : today - (ref_partner.create_date + timedelta(days=1)),
                        "read" : True
                    })
            

            sorted_data = sorted(notify, key=lambda x: x['date'], reverse=True)

            return sorted_data
        else:
            return {"success": False, "message": "user Not found"}



    @http.route('/api/admin/filter', type='json', auth="public", csrf=False, cors='*')
    def admin_filter(self, user_id=None, token=None,service_id=None, agent_id=None, coordinate_id=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if user.id:
            if not user.token == token:                
                return {"success": False, "message": "Invalid token"}
            service_domain = []
            coordinator_domain = [('role', '=', 'coordinate')]
            agent_domain = [('role', '=', 'agent')]

            # if service_id and coordinate_id:
            #     test_user = request.env['res.users'].sudo().search([('id', '=', coordinate_id)], limit=1)
            #     service_domain.append(('id','in',test_user.service_type.ids))
            #     agent_domain.append(('service_type', 'in', test_user.service_type.ids))

            if service_id:
                coordinator_domain.append(('service_type','in',service_id))
                agent_domain.append(('service_type','in',service_id))
            elif coordinate_id:
                test_user = request.env['res.users'].sudo().search([('id', '=', coordinate_id)], limit=1)
                service_domain.append(('id','in',test_user.service_type.ids))
                agent_domain.append(('service_type', 'in', test_user.service_type.ids))
            elif agent_id:
                test_user = request.env['res.users'].sudo().search([('id', '=', agent_id)], limit=1)
                service_domain.append(('id','in',test_user.service_type.ids))
                coordinator_domain.append(('service_type', 'in', test_user.service_type.ids))


            all_service = []
            all_coordinators = []
            all_agents = []

            service_fetchs = request.env['service.service'].sudo().search(service_domain)
            coordinators = request.env['res.users'].sudo().search(coordinator_domain)
            agents = request.env['res.users'].sudo().search(agent_domain)
            for agent in agents:
                all_agents.append({"id": agent.id,
                "name": agent.name})
            for coordinator in coordinators:
                all_coordinators.append({"id": coordinator.id,
                "name": coordinator.name})
            for service_fetch in service_fetchs:
                all_service.append({"id": service_fetch.id,
                "name": service_fetch.name})

            return {"success": True, "all_service": all_service,
                'all_coordinators' : all_coordinators,
                'all_agents' : all_agents}
        else:
            return {"success": False, "message": "user not found"}



    @http.route('/api/admin/ref_notification', type='json', auth="public", csrf=False, cors='*')
    def admin_ref_notification(self, filter='days', limit=6, start_date=None, end_date=None,user_id=None, token=None,service_id=None):
        users = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
        if users.id:
            if not users.token == token:                
                return {"success": False, "message": "Invalid token"}

            lead_escalation = request.env['ir.config_parameter'].sudo().get_param('lead_escalation')
            lead_escalation_hour = float(lead_escalation)
            leads = request.env['crm.lead'].sudo().search([("referral_partner","!=",False),('stage_id.id','=',1)])
            today = datetime.now()
            notify = []
            ref_partners = request.env['res.users'].sudo().search([('role', '=', 'referral_partner')])
            for ref_partner in ref_partners:
                if ref_partner.working:
                    check_valide = ref_partner.user_doc_ids.mapped("is_validated")
                    if False not in check_valide:
                        all_leads = request.env['crm.lead'].sudo().search([("referral_partner.id","=",ref_partner.id)])
                        check_leads = request.env['crm.lead'].sudo().search([("referral_partner.id","=",ref_partner.id),('stage_id.id','=',5)])
                        lead_reasons_array = []
                        for check_lead in check_leads:
                            lead_reasons = request.env['crm.lead.lost'].sudo().search([('lead_ids','=',check_lead.id)])
                            for lead_reason in lead_reasons:
                                lead_reasons_array.append({
                                    "select_reason" : lead_reason.lost_reason_id.name,
                                    "description" : lead_reason.lost_feedback,
                                    "service" : check_lead.service_id.name 
                                })
                        referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('partner_lost_lead')
                        comapany_id = int(referral_comapany_id)
                        if len(all_leads) >= comapany_id:
                            if len(check_leads) == comapany_id: 
                                notify.append({
                                    "id" : ref_partner.id,
                                    "record": 'froud',
                                    "description" : f"Referral Partner {ref_partner.name} has lost all created referrals.",
                                    "name" : ref_partner.name,
                                    "email" : ref_partner.login,
                                    "mobile" : ref_partner.mobile,
                                    "reason" : lead_reasons_array,
                                    "busines_name" : ref_partner.busines_name,
                                    "busines_type" : ref_partner.busines_type,
                                    "read" : True,
                                    "date" : today,
                                    "total_lead" : len(all_leads),
                                    "lost_lead" : len(check_leads),
                                    "user_services" : [ser.name for ser in ref_partner.service_type]
                                    })
            for lead in leads:
                updated_date = lead.write_date + timedelta(minutes=lead_escalation_hour)
                if today > updated_date:
                    if lead.agent_id.name == False:
                        name = f"{lead.name} - Referral created  {today - lead.create_date} ago is yet to be assigned by the coordinator."
                        record= "agent_assign"
                        email= [seoemail.login for seoemail in lead.co_ordinator ]
                        
                    else:

                        name = f"{lead.name} - The referral created  {today - lead.write_date} ago is still pending action from Agent {lead.agent_id.name}"
                        record= "referral_status"
                        email= lead.agent_id.login
                        
                    

                    notify.append({
                        "id" : lead.id,
                        "record": record,
                        "email":email,
                        "coordinator_id": lead.co_ordinator.ids,
                        "agent_id": lead.agent_id.id if lead.agent_id.id else "",
                        "description" : name,
                        "service_name" : lead.service_id.name,
                        "service_id" : lead.service_id.id,
                        "date": lead.create_date,
                        "task_date" : lead.create_date + timedelta(days=1),
                        "time_diff" : today - (lead.create_date + timedelta(days=1)),
                        "write_date" : lead.write_date,
                        "read" : True
                    })

            sorted_data = sorted(notify, key=lambda x: x['date'], reverse=True)

            return sorted_data
        else:
            return {"success": False, "message": "user Not found"}



    @http.route('/api/admin/agent_escalation', type='json', auth="public", methods=['POST'], csrf=False, cors='*')
    def admin_agent_escalation(self, user_id=None,token=None, lead_id=None, message=None ,record=None):
        try:
            user = request.env['res.users'].sudo().search([('id', '=', user_id),('token', '=', token)], limit=1)
            lead = request.env['crm.lead'].sudo().search([('id', '=', lead_id)], limit=1)
            
            if not user or not lead:
                return {"success": False, "message": "User or Lead not found"}
            
           
            if not lead.co_ordinator:
                return {"success": False, "message": "Lead has no assigned coordinator"}

           
            coordinator = lead.co_ordinator[:1]   
            
            if record == 'agent_assign':
                escalation = request.env['ref.escalation'].sudo().create({
                    'user_id': coordinator.id,
                    'lead_id': lead.id,
                    'message': message or "No specific message provided",
                    'number': lead.escalation_count + 1
                })
                lead.sudo().write({
                    'escalation_count': lead.escalation_count + 1
                })
            elif record == 'referral_status':
                escalation = request.env['ref.escalation'].sudo().create({
                    'user_id': lead.agent_id.id,
                    'lead_id': lead.id,
                    'message': message or "No specific message provided",
                    'number': lead.escalation_count + 1
                })
                lead.sudo().write({
                    'escalation_count': lead.escalation_count + 1
                })
            else:
                return {"success": False, "message": "Something is wrong"}

           
            template = request.env.ref("Referral-Odoo.new_email_agent_escalation")
            smtp_server = request.env['ir.mail_server'].sudo().search([], limit=1)

            if not smtp_server:
                return {"success": False, "message": "SMTP server not configured"}

            if not smtp_server.smtp_user:
                return {"success": False, "message": "SMTP username not configured"}
            
            
            if record == 'agent_assign':
                email_values = {
                    'email_cc': False,
                    'auto_delete': False,
                    'message_type': 'user_notification',
                    'scheduled_date': False,
                    'email_from': smtp_server.smtp_user,
                    'email_to': coordinator.login
                }
            elif record == 'referral_status':
                email_values = {
                    'email_cc': False,
                    'auto_delete': False,
                    'message_type': 'user_notification',
                    'scheduled_date': False,
                    'email_from': smtp_server.smtp_user,
                    'email_to': lead.agent_id.login
                }
            
            
            if template:
                try:
                    status = template.sudo().with_context(lead=lead, user=user, message=message ).send_mail(user.id, force_send=True, email_values=email_values)
                    if status:
                        return {"success": True, "message": "Escalation email sent successfully"}
                    else:
                        return {"success": False, "message": "Failed to send escalation email"}
                except Exception as e:
                    return {"success": False, "message": f"Error sending email: {str(e)}"}
            else:
                return {"success": False, "message": "Email template not found"}

        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}



    @http.route('/api/admin/coordinator_fetch', type='json', auth="public", methods=['POST'], csrf=False, cors='*')
    def api_admin_coordinator_fetch(self, user_id=None, partner_id=None, token=None):
        try:
            user= request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
            if user.id:
                coordinate_array = []
                if user.token != token:
                    return {"success": False, "message": "Invalid token"}
                partner = request.env['res.users'].sudo().search([('id', '=', partner_id)], limit=1)
                coordinates = request.env['res.users'].sudo().search([('role', '=', 'coordinate'),('service_type.id','in',partner.service_type.ids)])

                for coordinate in coordinates:
                    coordinate_array.append({'id':coordinate.id,
                    'name': coordinate.name})

                return {"success": False, "message": coordinate_array}


            else:
                return {"success": False, "message": "User Not Found"}

        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}


    @http.route('/api/admin/ref/coordinator', type='json', auth="public", methods=['POST'], csrf=False, cors='*')
    def fetch_coordinator_referal(self, user_id=None, lead_id=None, token=None):
        try:
            
            user = request.env['res.users'].sudo().search([('id', '=', user_id),('token', '=', token)], limit=1)
            if not user:
                return {"success": False, "message": "User not found"}

        
            lead = request.env['crm.lead'].sudo().search([('id', '=', lead_id)], limit=1)
            if not lead:
                return {"success": False, "message": "Lead not found"}

         
            service_id = lead.service_id.id if lead.service_id else None
            if not service_id:
                return {"success": False, "message": "Lead does not have an associated service"}

      
            coordinators = request.env['res.users'].sudo().search([
                ('role', '=', 'coordinate'),   
                ('service_type', 'in', [service_id])   
            ])

            if not coordinators:
                return {"success": False, "message": "No coordinators found for the lead's service"}
            coordinator_details = []
            for coordinator in coordinators:
                coordinator_details.append({
                    "id": coordinator.id,
                     "name": coordinator.name,
                     
                    "role": "coordinate"   
                })
            service_info = {
                "service_id": lead.service_id.id,
                "service_name": lead.service_id.name,
               
            }
            return {
                "success": True,
                "message": "Coordinator data fetched successfully",
                "coordinators": coordinator_details,
                "service_info": service_info
            }

        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}

     
     
    @http.route('/api/admin/update_coordinator', type='json', auth="public", methods=['POST'], csrf=False, cors='*')
    def update_coordinator(self, user_id=None, token=None, lead_id=None, new_co_id=None):
        try:
            user_val= request.env['res.users'].sudo().search([('id', '=', user_id),('token', '=', token)], limit=1)
            if not user_val:
                return {"success": False, "message": "User not found"}
           
            lead = request.env['crm.lead'].sudo().search([('id', '=', lead_id)], limit=1)
            if not lead:
                return {"success": False, "message": "Lead not found"}

            
            new_coordinator = request.env['res.users'].sudo().search([('id', '=', new_co_id)], limit=1)
            if not new_coordinator:
                return {"success": False, "message": "New coordinator not found"}

            
            lead.sudo().write({
                'co_ordinator': [(6, 0, [new_coordinator.id])] ,
                "escalation_count":lead.escalation_count + 1,
            })

            
            return {
                "success": True,
                "message": "Coordinator updated successfully",
                "coordinator_name": new_coordinator.name
            }

        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}




    @http.route('/api/admin/partner_update', type='json', auth="public", methods=['POST'], csrf=False, cors='*')
    def partner_update(self, user_id=None, token=None, partner_id=None, status=None):
        user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if user.id:
            if user.token != token:
                return {"success": False, "message": "Invalid token"}

            partner = request.env['res.users'].sudo().search([('id', '=', partner_id)], limit=1)

            if partner.id:
                if status:
                    partner.sudo().write({'working': True})
                    template = request.env.ref("Referral-Odoo.new_emai_referral_partner_approve")

                    smtp_server = request.env['ir.mail_server'].sudo().search([])

                    email_values = {
                        'email_cc': False,
                        'auto_delete': False,
                        'message_type': 'user_notification',
                        'recipient_ids': [],
                        'partner_ids': [],
                        'scheduled_date': False,
                        'email_from': smtp_server.smtp_user,
                        'email_to': partner.login
                    }

                    if template:
                        status = template.sudo().send_mail(partner.id, force_send=True, email_values=email_values)

                        return {"success": True, "message": "user activate"}
                    else:
                        return {"success": False, "message": "something wrong"}
                else:
                    partner.sudo().write({'working': False,'token':'aaaaaaaaaaaaaa'})
                    template = request.env.ref("Referral-Odoo.new_emai_referral_partner_fraud")

                    smtp_server = request.env['ir.mail_server'].sudo().search([])

                    email_values = {
                        'email_cc': False,
                        'auto_delete': False,
                        'message_type': 'user_notification',
                        'recipient_ids': [],
                        'partner_ids': [],
                        'scheduled_date': False,
                        'email_from': smtp_server.smtp_user,
                        'email_to': partner.login
                    }

                    if template:
                        status = template.sudo().send_mail(partner.id, force_send=True, email_values=email_values)

                        return {"success": True, "message": "user deactivate"}
                    else:
                        return {"success": False, "message": "something wrong"}
            else:
                return {"success": False, "message": "partner not found"}
        else:
                return {"success": False, "message": "user not found"}          

            
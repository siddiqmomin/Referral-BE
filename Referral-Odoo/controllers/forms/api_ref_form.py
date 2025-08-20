
from odoo import http
from odoo.http import request
from odoo.exceptions import AccessError


class FormData(http.Controller):
    @http.route('/api/ref/forms/data', type='json', auth='public', methods=['POST'], cors="*" )
    def get_ref_forms_data(self):

        try:
            forms = request.env.ref('Referral-Odoo.default_ref_from_data').sudo().search([])
            if not forms:
                return('No forms record found with the provided ID.')

            forms_data = {
                
                'label': forms.label or "",
                'heading': forms.heading or "",
                'slogan': forms.slogan or "",
                'description': forms.description or "",
                'back_image': f"/web/image?model=referral.assetform&id={forms.id}&field=back_image" if forms.back_image else "",
            }

            return forms_data

        except Exception as e:
            return {"error": str(e)}



    @http.route('/api/salesperson/stages/counts', auth="public", type="json", methods=["POST"], cors="*")
    def get_salesperson_stage_counts(self, **kwargs):
        try:
            token = kwargs.get('token')
            user_id = kwargs.get('user_id')

            if not token or not user_id:
                raise ValueError("Missing token or user_id.")

            salesperson = request.env['res.users'].sudo().search([('token', '=', token), ('id', '=', user_id)], limit=1)
            if not salesperson:
                raise AccessError("Invalid token or user_id.")

            stages = request.env['crm.stage'].sudo().search([])
            stage_counts = {stage.name: {"count": 0, "clients": []} for stage in stages}
            # Add "Lost" stage to the dictionary
            stage_counts['Lost'] = {"count": 0, "clients": []}

            leads = request.env['crm.lead'].sudo().search([('user_id', '=', salesperson.id),('active', 'in', [True, False])])
            total_count = 0 
            total_commission = 0
            exp_total_commission = 0
            for lead in leads:
                if lead.active:
                    stage_name = lead.stage_id.name
                else:
                    stage_name = 'Lost'
                
                if stage_name in stage_counts:
                    service_name = lead.service_id.name if lead.service_id else "No Service"
                    stage_counts[stage_name]["count"] += 1
                    total_count += 1
                    commission_amt = lead.commission_amount
                    exp_total_commission += lead.commission_amount
                    stage_counts[stage_name]["clients"].append({
                        "client_name": lead.name,
                        "email": lead.email_from,
                        "phone": lead.phone,
                        "service_name": service_name,
                        "prize_range":lead.prize_range_id.prize_names,
                        "deal_prize":lead.deal_done,
                        "commission_%":lead.commission_percentage,
                        "commission_amt":lead.commission_amount,
                        "created_on": lead.create_date.strftime('%Y-%m-%d %H:%M:%S'),  # Include the creation date
                        "last_stage_update": lead.date_last_stage_update.strftime('%Y-%m-%d %H:%M:%S') if lead.date_last_stage_update else None,  # Last stage update
                    })

                if stage_name == 'Won':
                    total_commission += commission_amt   

            return {
                "salesperson_name": salesperson.name,
                "total_count": total_count,
                "total_commission": total_commission,
                "exp_total_commission": exp_total_commission,
                "stage_counts": stage_counts
                
            }

        except AccessError as e:
            return {"success": False, "message": str(e)}



    @http.route('/api/salesperson/stages/countss', auth="public", type="json", methods=["POST"], cors="*")
    def get_salesperson_stage_countss(self, **kwargs):
        try:
            token = kwargs.get('token')
            user_id = kwargs.get('user_id')
            page = int(kwargs.get('page', 1))  # Default to page 1 if not provided
            page_size = int(kwargs.get('page_size', 4))  # Default to 4 records per page

            if not token or not user_id:
                raise ValueError("Missing token or user_id.")

            salesperson = request.env['res.users'].sudo().search([('token', '=', token), ('id', '=', user_id)], limit=1)
            if not salesperson:
                raise AccessError("Invalid token or user_id.")

            stages = request.env['crm.stage'].sudo().search([])
            stage_counts = {stage.name: {"count": 0, "clients": []} for stage in stages}
            # Add "Lost" stage to the dictionary
            stage_counts['Lost'] = {"count": 0, "clients": []}

            leads = request.env['crm.lead'].sudo().search([('user_id', '=', salesperson.id), ('active', 'in', [True, False])])
            total_count = 0 
            total_commission = 0
            exp_total_commission = 0

            for lead in leads:
                if lead.active:
                    stage_name = lead.stage_id.name
                else:
                    stage_name = 'Lost'
                
                if stage_name in stage_counts:
                    # Increment the count for this stage
                    service_name = lead.service_id.name if lead.service_id else "No Service"
                    stage_counts[stage_name]["count"] += 1
                    # Add lead details to the clients list
                    total_count += 1
                    commission_amt = lead.commission_amount
                    exp_total_commission += lead.commission_amount
                    stage_counts[stage_name]["clients"].append({
                        "client_name": lead.name,
                        "email": lead.email_from,
                        "phone": lead.phone,
                        "service_name": service_name,
                        "prize_range": lead.prize_range_id.prize_names,
                        "deal_prize": lead.deal_done,
                        "commission_%": lead.commission_percentage,
                        "commission_amt": lead.commission_amount,
                        "created_on": lead.create_date.strftime('%Y-%m-%d %H:%M:%S'),
                        "last_stage_update": lead.date_last_stage_update.strftime('%Y-%m-%d %H:%M:%S') if lead.date_last_stage_update else None,
                    })

                if stage_name == 'Won':
                    total_commission += commission_amt

            # Implement pagination
            paginated_stage_counts = {stage: stage_counts[stage] for i, stage in enumerate(stage_counts)
                                    if (i >= (page - 1) * page_size) and (i < page * page_size)}

            return {
                "salesperson_name": salesperson.name,
                "total_count": total_count,
                "total_commission": total_commission,
                "exp_total_commission": exp_total_commission,
                "stage_counts": paginated_stage_counts,
                "page": page,
                "page_size": page_size,
                "total_pages": (len(stage_counts) + page_size - 1) // page_size
            }

        except AccessError as e:
            return {"success": False, "message": str(e)}



    @http.route('/api/create_feedback', type='json', auth='public', methods=['POST'], csrf=False, cors="*")
    def create_feedback(self,user_id = None, token=None,lead_id=None,feedback=None, **kwargs):
         
        referral_partner = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if referral_partner.id:
            if not referral_partner.token == token:                
                return {"success": False, "message": "Invalid token"}
        
          
        lead = request.env['crm.lead'].sudo().search([("id",'=',lead_id)], limit=1)
        
          
        feedback_record = request.env['referral.feedback'].sudo().create({
            "feedback" :  feedback,
            "crm_lead_id" : lead.id,
            "referral_partner" : referral_partner.id,
            "is_system" : False
        })
        
        return {
            'status': 'success',
            'message': 'Feedback created successfully',
            'data': {
                # "lead" : lead.all_feedback.id,
                'feedback_id': feedback_record.id,
                'feedback': feedback_record.feedback,
            }
        }






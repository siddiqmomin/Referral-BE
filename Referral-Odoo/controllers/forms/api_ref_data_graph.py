import logging
from odoo import http, fields
from odoo.http import request
from datetime import timedelta
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)

class ReferralDashboardController(http.Controller):

    @http.route('/api/referral/graph/lines', type='json', auth="public", cors='*', methods=['POST'])
    def referral_line_graphs_apis(self, filter='days', start_date=None, end_date=None, salesperson_id=None, token=None):
        if not salesperson_id:
            return {"success": False, "message": "salesperson_id is required."}

        salesperson = request.env['res.users'].sudo().search([('id', '=', salesperson_id),('token', '=', token)], limit=1)
        
        if not salesperson:
            return {"success": False, "message": "Salesperson not found."}

        today = fields.Date.today()

        start_date = fields.Date.from_string(start_date) if start_date else today
        end_date = fields.Date.from_string(end_date) if end_date else today

        referrals = request.env['crm.lead'].sudo().search([
            ('user_id', '=', salesperson.id),
            ('active', 'in', [True, False]),
            ('create_date', '>=', start_date),
            ('create_date', '<=', end_date)
        ])

        active_referrals = referrals.filtered(lambda r: r.active)
        lost_referrals = referrals.filtered(lambda r: not r.active)

        all_stages = request.env['crm.stage'].sudo().search([])
        stage_counts = {stage.name: 0 for stage in all_stages}
        
        result = {}
        client_details = []

        if filter == 'days':
            current_date = start_date
            while current_date <= end_date:
                date_key = current_date.strftime('%Y-%m-%d')
                result[date_key] = {"total_referrals": 0}
                current_date += timedelta(days=1)

            for referral in referrals:
                referral_date = referral.create_date.date().strftime('%Y-%m-%d')
                if referral_date in result:
                    result[referral_date]['total_referrals'] += 1
                    client_details.append({
                        'client_name': referral.partner_id.name,
                        'email': referral.partner_id.email,
                        'phone': referral.partner_id.phone,
                        'stage': 'Lost' if not referral.active else referral.stage_id.name,
                        'created_on': referral.create_date,
                        'service_name': referral.service_id.name if referral.service_id else "No Service"
                    })

        elif filter == 'weeks':
            current_date = start_date
            while current_date <= end_date:
                week_key = current_date.strftime('%Y-%U')
                result[week_key] = {"total_referrals": 0}
                current_date += timedelta(weeks=1)

            for referral in referrals:
                week_key = referral.create_date.strftime('%Y-%U')
                if week_key in result:
                    result[week_key]['total_referrals'] += 1
                    client_details.append({
                        'client_name': referral.partner_id.name,
                        'email': referral.partner_id.email,
                        'phone': referral.partner_id.phone,
                        'stage': 'Lost' if not referral.active else referral.stage_id.name,
                        'created_on': referral.create_date,
                        'service_name': referral.service_id.name if referral.service_id else "No Service"
                    })

        elif filter == 'months':
            current_date = start_date.replace(day=1)
            while current_date <= end_date:
                month_key = current_date.strftime('%Y-%m')
                result[month_key] = {"total_referrals": 0}
                current_date = (current_date.replace(day=28) + timedelta(days=4)).replace(day=1)

            for referral in referrals:
                month_key = referral.create_date.strftime('%Y-%m')
                if month_key in result:
                    result[month_key]['total_referrals'] += 1
                    client_details.append({
                        'client_name': referral.partner_id.name,
                        'email': referral.partner_id.email,
                        'phone': referral.partner_id.phone,
                        'stage': 'Lost' if not referral.active else referral.stage_id.name,
                        'created_on': referral.create_date,
                        'service_name': referral.service_id.name if referral.service_id else "No Service"
                    })

        elif filter == 'years':
            current_year = start_date.year
            end_year = end_date.year
            for year in range(current_year, end_year + 1):
                year_key = str(year)
                result[year_key] = {"total_referrals": 0}

            for referral in referrals:
                year_key = referral.create_date.strftime('%Y')
                if year_key in result:
                    result[year_key]['total_referrals'] += 1
                    client_details.append({
                        'client_name': referral.partner_id.name,
                        'email': referral.partner_id.email,
                        'phone': referral.partner_id.phone,
                        'stage': 'Lost' if not referral.active else referral.stage_id.name,
                        'created_on': referral.create_date,
                        'service_name': referral.service_id.name if referral.service_id else "No Service"
                    })


        date_data = []
        referral_counts = []

        for date, data in sorted(result.items()):
            date_data.append(str(date))
            referral_counts.append(data['total_referrals'])

        for lead in active_referrals:
            stage_name = lead.stage_id.name
            stage_counts[stage_name] += 1

        stage_counts['Lost'] = len(lost_referrals)

        total_count = len(referrals)

        return {
            'total_count': total_count,
            'stage_counts': stage_counts,
            "date_data": date_data,
            "referral_counts": referral_counts,
            "client_details": client_details  
        }
        


    @http.route('/api/salesperson/clients', type='json', auth='public', methods=['POST'],cors='*')
    def get_salesperson_clients(self, salesperson_id, start_date, end_date, token):
        try:
            start_date = fields.Date.from_string(start_date)
            end_date = fields.Date.from_string(end_date)

            salesperson_id = int(salesperson_id)

            salesperson = request.env['res.users'].sudo().search([
                ('id', '=', salesperson_id),
                ('token', '=', token)
            ], limit=1)

            if not salesperson:
                return {'error': 'Salesperson not found or token mismatch'}

            _logger.info(f"Salesperson found: {salesperson.name}")


            leads = request.env['crm.lead'].sudo().search([
                ('user_id', '=', salesperson.id),
                ('create_date', '>=', start_date),
                ('create_date', '<=', end_date),
                ('active', 'in', [True, False])
            ])

            client_details = []
            for lead in leads:

                client_details.append({
                    'client_name': lead.partner_id.name,
                    'email': lead.partner_id.email,
                    'phone': lead.partner_id.phone,
                    'stage': lead.stage_id.name,
                    'created_on': lead.create_date,
                    'service_name': lead.service_id.name if lead.service_id else "No Service"
                })

            total_count = len(leads)

            return {
                'salesperson': salesperson.name,
                'total_count': total_count,
                'clients': client_details
            }

        except Exception as e:
            _logger.error(f"Error occurred: {str(e)}")
            return {'error': str(e)}





















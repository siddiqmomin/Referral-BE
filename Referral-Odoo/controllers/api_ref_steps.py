from odoo import http
from odoo.http import request

class StepsController(http.Controller):
    @http.route('/referral/steps', type='json', auth='public', methods=['POST'], cors="*")
    def get_services_steps(self):
        steps = request.env['steps.steps'].sudo().search([])
        step_list = []
        for step in steps:
            step_list.append({
                'id':step.id,
                'name': step.name,
                'step_image': f"/web/image?model=steps.steps&id={step.id}&field=step_image" if step.step_image else "",
                'title': step.title if step.title else "",
                'description':step.description if step.description else "",
                'link': step.link if step.link else "/"
            })
        return  step_list
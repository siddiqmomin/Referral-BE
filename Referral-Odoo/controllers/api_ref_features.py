from odoo import http
from odoo.http import request

class FeaturesController(http.Controller):
    @http.route('/ref/features', type='json', auth='public', methods=['POST'], cors="*")
    def get_services_steps(self):
        try:
            steps = request.env['ref.features'].sudo().search([])
            feature_list = []
            for step in steps:
                feature_list.append({
                    'id': step.id,
                    'title': step.title if step.title else "",
                    'image': f"/web/image?model=ref.features&id={step.id}&field=image" if step.image else "",
                    'description': step.description if step.description else "",
                })
            return feature_list
        except Exception as e:
            return {"error": str(e)}

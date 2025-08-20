from odoo import http
from odoo.http import request

class NewsletterController(http.Controller):

    @http.route('/ref/newsletters', type='json', auth='public', methods=['POST'], cors="*")
    def get_newsletters(self):
        newsletters = request.env['ref.newsletter'].search([])
        result = []
        for newsletter in newsletters:
            result.append({
                'id': newsletter.id,
                'heading': newsletter.heading,
                'subheading': newsletter.subheading,
                'bgimage': f"/web/image?model=ref.newsletter&id={newsletter.id}&field=bgimage" if newsletter.bgimage else "",
                'image': f"/web/image?model=ref.newsletter&id={newsletter.id}&field=image" if newsletter.image else "",
            })
        return result
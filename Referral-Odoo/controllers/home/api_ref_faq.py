from odoo import http
from odoo.http import request
import json

class FaqController(http.Controller):
    
    @http.route('/ref/faqs', type='json', auth='public', methods=['POST'], cors="*")
    def get_faqs(self, **kwargs):
        faq_records = request.env.ref('Referral-Odoo.ref_faq_data_view').sudo()
        faqs = []
        for faq in faq_records:
            faqs.append({
                 'heading': faq.heading if faq.heading else "",
 
                'faq_data': [{
                    'question': line.question,
                    'answer': line.answer
                } for line in faq.faq_lines]
            })
        return  faqs




class Testimonial(http.Controller):    
    @http.route('/ref/homepage/testimonial/', auth="public", type="json", cors="*")
    def get_testimonials(self, language='en_US'):
        try:
            testimonial_section = request.env.ref('Referral-Odoo.ref_test_data_view').sudo()

            # if not testimonial_section:
            #     return {
            #         "title": "",
            #         "description": "",
            #         "testimonials": []
            #     }

            testimonial_list = []

            testimonials = http.request.env["ref.homepage.testimonial"].sudo().search([])

            if testimonial_section.is_active:
                for testimonial in testimonials:
                    testimonial_list.append({
                        "id": testimonial.id,
                        "name_of_reviewer": testimonial.name_of_reviewer,
                        "social_media_link": testimonial.social_media_link if testimonial.social_media_icon else "",
                        "social_media_icon": f"/web/image?model=ref.homepage.testimonial&id={testimonial.id}&field=social_media_icon" if testimonial.social_media_icon else "",
                        "social_media_icon_alternate_text": testimonial.social_media_icon_alternate_text if testimonial.social_media_icon_alternate_text else "",
                        "review": testimonial.review,
                        "star_rating": testimonial.star_rating
                    })
            
            return {
                "title": testimonial_section.heading,
                "is_active": testimonial_section.is_active,
                "testimonial_list": testimonial_list
            }

        except Exception as e:
            return {"error": str(e)}


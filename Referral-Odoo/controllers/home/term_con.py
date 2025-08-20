from odoo import http
from odoo.http import request

class TermconditionController(http.Controller):

    @http.route('/ref/term', type='json', auth='public', methods=['POST'], cors="*")
    def get_term(self):
        term_records = request.env.ref('Referral-Odoo.ref_term_data_view').sudo()
        child =[]

        if term_records:
            for term in term_records.faq_lines:
                child.append({
                    "question" : term.question,
                    "answer"  : term.answer
                })

            return {"result" : True,"title": term_records.heading, "image":f"/web/image?model=ref.term&id={term_records.id}&field=image" if term_records.image else ""  , "description": child}
        else:
            return {"result" : False, "message": "Record not found"}



    @http.route('/ref/policy', type='json', auth='public', methods=['POST'], cors="*")
    def get_policy(self):
        term_records = request.env.ref('Referral-Odoo.ref_policy_data_view').sudo()
        child =[]

        if term_records:
            for term in term_records.faq_lines:
                child.append({
                    "question" : term.question,
                    "answer"  : term.answer
                })

            return {"result" : True,"title": term_records.heading, "image":f"/web/image?model=ref.policy&id={term_records.id}&field=image" if term_records.image else ""  , "description": child}
        else:
            return {"result" : False, "message": "Record not found"}



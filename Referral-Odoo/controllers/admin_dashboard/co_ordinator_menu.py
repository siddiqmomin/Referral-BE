from odoo import http ,fields
from odoo.http import request
from datetime import datetime, timedelta

class Admin_Referral_Dashboard(http.Controller):
    
    @http.route('/api/admin/co_ordinator_validate', auth="public",methods=['POST'], type="json", cors="*")
    def co_ordinator_validate(self, user_id=None, token=None, co_id=None,reasons=None, documents=[]):

        coordinate = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

        if coordinate.id:
            if not coordinate.token == token:                
                return {"success": False, "message": "Invalid token"}

        co_ordinator = request.env['res.users'].sudo().search([('id', '=', co_id)], limit=1)

        if co_ordinator:
            

                for ref_doc in co_ordinator.user_doc_ids:
                    for doc in documents:
                        if ref_doc.id == doc.get("doc_id"):
                            if doc.get("status"):
                                ref_doc.sudo().write({ "is_validated" : True,
                                "is_rejected" : False })
 
                            else:
                                ref_doc.sudo().write({ "is_validated" : False,
                                "is_rejected" : True,
                                "reasons": reasons  })
              
                check_valide = co_ordinator.user_doc_ids.mapped("is_validated")
                check_reject = co_ordinator.user_doc_ids.mapped("is_rejected")

                if len(check_valide) == 0 or False not in check_valide:

                    
                    return {"success": True, "message": "User Validate"}

                elif len(check_reject) == 0 or False not in check_reject:
                    return {"success": False, "message": "User reject"}
                elif len(check_reject) == 0 or True in check_reject:
                    return {"success": False, "message": "One document reject"}
                else:
                    return {"success": True, "message": "One document validate"}

                 
        else:
            {"success": False, "message": "user not found"}
   

   
    @http.route('/api/admin/all_coordinator', auth="public", methods=['POST'], type="json", cors="*")
    def admin_all_co_ordinator(self, user_id=None, token=None,start_date=None,end_date=None):
        try:
            coordinate = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)

            if coordinate.id:
                if not coordinate.token == token:
                    return {"success": False, "message": "Invalid token"}
            if start_date and end_date:
                 
                ref_partner = request.env['res.users'].sudo().search([("role", "=", "coordinate"),('create_date', '>=', start_date),('create_date', '<=', end_date)])
                ref_partner_array = []

                if ref_partner:
                    for ref in ref_partner:
                        doc_array = []
                        reasons = ''
                        invalid = ref.user_doc_ids.mapped('is_validated')
                        reject = ref.user_doc_ids.mapped('is_rejected')

                         
                        ref_services = []
                        for ref_service in ref.service_type:
                            ref_services.append({
                                "service_id": ref_service.id,
                                "service_name": ref_service.name,
                                "service_slug": ref_service.slug
                            })

                        if False in invalid:
                            for doc in ref.user_doc_ids:
                                doc_array.append({
                                    "doc_id": doc.id,
                                    "doc_name": doc.doc_name,
                                    "status": doc.is_validated,
                                    "document": f"/web/image?model=res.users.docs&id={doc.id}&field=document",
                                    # "doc_binary" : doc.document
                                })
                                reasons = doc.reasons

                            ref_partner_array.append({
                                "id": ref.id,
                                "name": ref.name,
                                "email": ref.login,
                                "mobile": ref.mobile,
                                "reason_text": reasons if reasons else '',
                                "busines_name": ref.busines_name,
                                "busines_type": ref.busines_type,
                                "date":ref.create_date,
                                "service_types": ref_services,   
                                "document": doc_array,
                                "status": False,
                                "reject": True if False not in reject else False
                            })

                        elif not False in invalid:
                            for doc in ref.user_doc_ids:
                                doc_array.append({
                                    "doc_id": doc.id,
                                    "doc_name": doc.doc_name,
                                    "status": doc.is_validated,
                                    "document": f"/web/image?model=res.users.docs&id={doc.id}&field=document",
                                     
                                })
                                reasons = doc.reasons

                            ref_partner_array.append({
                                "id": ref.id,
                                "name": ref.name,
                                "email": ref.login,
                                "mobile": ref.mobile,
                                "reason_text": reasons if reasons else '',
                                "busines_name": ref.busines_name,
                                "busines_type": ref.busines_type,
                                "date":ref.create_date,
                                "service_types": ref_services,   
                                "document": doc_array,
                                "status": True,
                                "reject": True if False not in reject else False
                            })

                if ref_partner_array:
                    return {"success": True, "message": ref_partner_array}
                else:
                    return {"success": False, "message": ref_partner_array}
            else:
                return {"success": False, "message": "user not found"}

        except Exception as e:
            return {"success": False, "message": str(e)}
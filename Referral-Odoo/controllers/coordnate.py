from odoo import http
from odoo.http import request
import random
import string

class CoordinateAcessController(http.Controller):
    @http.route('/api/ref/co_access', auth="public",methods=['POST'], type="json", cors="*")
    def coordinate_access(self, id=None, token=None):
        try:
            coordinate = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)

            if coordinate.id:
                if not coordinate.token == token:
                    
                    return {"success": False, "message": "Invalid token"}
                all_services = []
                for ser in coordinate.service_type:
                    all_services.append(ser.slug)

                # service_array = []
                # for ser in coordinate
            all_servic = coordinate.service_type   
            ref_partner = request.env['res.users'].sudo().search([("role","=","referral_partner")])
            # ,('service_type', 'in', coordinate.service_type.slug)
            ref_partner_array = []

            if ref_partner:
                for ref in ref_partner:
                    refser_array = []
                    for refser in ref.service_type:
                        refser_array.append(refser.slug)

                    if any(item in refser_array for item in all_services):

                        invalid = ref.user_doc_ids.mapped('is_validated')
                        if False in invalid:
                            doc_array = []
                            for doc in ref.user_doc_ids:
                                doc_array.append({
                                    "doc_id" : doc.id,
                                    "doc_name" : doc.doc_name,
                                    "status":doc.is_validated,
                                    "document" : f"/web/image?model=res.users.docs&id={doc.id}&field=document"
                                })
                            ref_partner_array.append({
                                "id" : ref.id,
                                "name" : ref.name,
                                "email" : ref.login,
                                "mobile" : ref.mobile,
                                "busines_name" : ref.busines_name,
                                "busines_type" : ref.busines_type,
                                "document" : doc_array,
                                # "status":ref.stage
                            })
            if ref_partner_array:
                return {"success": True, "message": ref_partner_array}
            else:
                return {"success": False, "message": ref_partner_array}


        except Exception as e:
            return {"success": False, "message": str(e)}
        
        
    @http.route('/api/ref/coordinate_all_referral', auth="public",methods=['POST'], type="json", cors="*")
    def coordinate_all_referral(self, id=None, token=None):
        try:
            coordinate = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)

            if coordinate.id:
                if not coordinate.token == token:
                    
                    return {"success": False, "message": "Invalid token"}
                all_services = []
                for ser in coordinate.service_type:
                    all_services.append(ser.slug)


                all_servic = coordinate.service_type   
                ref_partner = request.env['res.users'].sudo().search([("role","=","referral_partner"),"|",("my_coordinate","=",coordinate.id),("my_coordinate","=",False)],order='write_date desc')
                ref_partner_array = []

                if ref_partner:
                    for ref in ref_partner:
                        refser_array = []
                        for refser in ref.service_type:
                            refser_array.append(refser.slug)

                        if any(item in refser_array for item in all_services):
                            reasons = ''

                            invalid = ref.user_doc_ids.mapped('is_validated')
                            reject = ref.user_doc_ids.mapped('is_rejected')
                            if False in invalid:
                                doc_array = []
                                for doc in ref.user_doc_ids:
                                    doc_array.append({
                                        "doc_id" : doc.id,
                                        "doc_name" : doc.doc_name,
                                        "status":doc.is_validated,
                                        "document" : f"/web/image?model=res.users.docs&id={doc.id}&field=document",
                                        # "doc_binary" : doc.document
                                    })
                                    reasons = doc.reasons
                                
                                ref_partner_array.append({
                                    "id" : ref.id,
                                    "name" : ref.name,
                                    "email" : ref.login,
                                    "mobile" : ref.mobile,
                                    "reason_text" : reasons if reasons else '',
                                    "busines_name" : ref.busines_name,
                                    "busines_type" : ref.busines_type,
                                    "document" : doc_array,
                                    "status":False,
                                    "reject" : True if False not in reject else False
                                    })
                            elif not False in invalid:
                                doc_array = []
                                for doc in ref.user_doc_ids:
                                    doc_array.append({
                                        "doc_id" : doc.id,
                                        "doc_name" : doc.doc_name,
                                        "status":doc.is_validated,
                                        "document" : f"/web/image?model=res.users.docs&id={doc.id}&field=document",
                                        # "doc_binary" : doc.document
                                    })
                                    reasons = doc.reasons
                                ref_partner_array.append({
                                    "id" : ref.id,
                                    "name" : ref.name,
                                    "email" : ref.login,
                                    "mobile" : ref.mobile,
                                    "reason_text" : reasons if reasons else '',
                                    "busines_name" : ref.busines_name,
                                    "busines_type" : ref.busines_type,
                                    "document" : doc_array,
                                    "status":True,
                                    "reject" : True if False not in reject else False
                                    })

                            
                if ref_partner_array:
                    return {"success": True, "message": ref_partner_array}
                else:
                    return {"success": False, "message": ref_partner_array}
            else:
                return {"success": False, "message": "user not found"}

        except Exception as e:
            return {"success": False, "message": str(e)}
     
    
    @http.route('/api/ref/ref_validate', auth="public",methods=['POST'], type="json", cors="*")
    def ref_validate(self, id=None, token=None, ref_id=None,reasons=None, coordinate_id=None, documents=[]):

        coordinate = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)

        if coordinate.id:
            if not coordinate.token == token:                
                return {"success": False, "message": "Invalid token"}

        ref_partner = request.env['res.users'].sudo().search([('id', '=', ref_id)], limit=1)

        if ref_partner:
            # check_validated= ref_partner.user_doc_ids.mapped("is_validated")

            # if ref_partner.my_coordinate.name == False:

                for ref_doc in ref_partner.user_doc_ids:
                    for doc in documents:
                        if ref_doc.id == doc.get("doc_id"):
                            if doc.get("status"):
                                ref_doc.sudo().write({ "is_validated" : True,
                                "is_rejected" : False })
                                ref_partner.sudo().write({"my_coordinate" : coordinate.id})

                            else:
                                ref_doc.sudo().write({ "is_validated" : False,
                                "is_rejected" : True,
                                "reasons": reasons  })
                # return {"success": False, "message": "document status update"}
                check_valide = ref_partner.user_doc_ids.mapped("is_validated")
                check_reject = ref_partner.user_doc_ids.mapped("is_rejected")

                if len(check_valide) == 0 or False not in check_valide:
                    if ref_partner.role == "referral_partner":
                        ref_partner.sudo().write({"dashboard_box": [
                                "totalreferrals",
                                "onholdreferrals",
                                "wonreferrals",
                                "lostreferrals",
                                "inprogressreferrals",
                                "pendingreferrals",
                                "totalcomission",
                                "withdrawalcomission",
                                "pendingcomission"
                            ],
                            "dashboard_graph": [
                                "linechart",
                                "donutchart",
                                "alldatapiegraph",
                                "CommissionAndWithdrawalChart"
                            ]
                        })

                    if coordinate.role == 'admin':
                        if coordinate_id:
                            ref_partner.sudo().write({
                                'my_coordinate' : coordinate_id
                            })

                    # template_validated = request.env.ref("Referral-Odoo.email_template_verify_doc")
                    # smtp_server = request.env['ir.mail_server'].sudo().search([], limit=1)

                    # if template_validated and smtp_server:
                    #     email_values = {
                    #         'email_cc': False,
                    #         'auto_delete': False,
                    #         'message_type': 'user_notification',
                    #         'recipient_ids': [],
                    #         'partner_ids': [],
                    #         'scheduled_date': False,
                    #         'email_from': smtp_server.smtp_user,
                    #         'email_to': ref_partner.login
                    #     }
                    #     status = template_validated.sudo().send_mail(ref_partner.id, force_send=True, email_values=email_values)
                    #     if status:
                    return {"success": True, "message": "User Validate"}

                elif len(check_reject) == 0 or False not in check_reject:
                    return {"success": False, "message": "User reject"}
                # elif len(check_reject) == 0 or True in check_reject:
                #     return {"success": False, "message": "One document reject"}
                else:
                    return {"success": True, "message": "One document validate"}

                # _logger.info(f"Validation email sent to {user.login}")
            # else:

            #     return {"success": False, "message": "user already Validate","dy_message" : f"User is already validate by {ref_partner.my_coordinate.name}"}
        else:
            {"success": False, "message": "user not found"}
            


    @http.route('/api/ref/abhi', auth="public",methods=['POST'], type="json", cors="*")
    def abhi(self, id=None):
        coordinate = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)

        return {"aa" : coordinate.dashboard_box ,"bb" : coordinate.dashboard_graph}
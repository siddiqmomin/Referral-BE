from odoo import http
from odoo.http import request

class KycController(http.Controller):

    @http.route('/api/kyc/get', type='json', auth='public', methods=['POST'], cors="*", csrf=False)
    def get_kyc_documents(self, id=None, token=None):
        try:
          
            user = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)
            if not user:
                return {"success": False, "message": "User not found."}

            if user.token != token:
                return {"success": False, "message": "Invalid token."}

      
            kyc_records = request.env['res.users.docs.kyc'].sudo().search([('user_id', '=', user.id)])
            kyc_docs = [{
                "id": rec.id,
                "user_id": rec.user_id.id,
                "doc_name": rec.doc_name,
                "url": f"/web/image?model=res.users.docs.kyc&id={rec.id}&field=document"
            } for rec in kyc_records]

            
            doc_records = request.env['res.users.docs'].sudo().search([('user_id', '=', user.id)])
            user_docs = [{
                "id": rec.id,
                "user_id": rec.user_id.id,
                "doc_name": rec.doc_name if hasattr(rec, 'doc_name') else "",
                "url": f"/web/image?model=res.users.docs&id={rec.id}&field=document"
            } for rec in doc_records]

            return {
                "success": True,
                "message": "Documents fetched",
                "kyc_documents": kyc_docs,
                "user_documents": user_docs
            }

        except Exception as e:
            return {"success": False, "message": "Error", "error": str(e)}



    @http.route('/api/kyc/post', type='json', auth='public', methods=['POST'], csrf=False, cors="*")
    def post_kyc_documents(self, id=None, token=None, documents=[]):
        try:
            user = request.env['res.users'].sudo().search([('id', '=', id)], limit=1)
            if not user:
                return {"success": False, "message": "User not found."}

            if user.token != token:
                return {"success": False, "message": "Invalid token."}

             

            for doc in documents:
                doc_name = doc.get('doc_name')
                document_data = doc.get('document')

                if not doc_name or not document_data:
                    continue   

                request.env['res.users.docs.kyc'].sudo().create({
                    'user_id': user.id,
                    'doc_name': doc_name,
                    'document': document_data   
                })

            return {"success": True, "message": "Documents uploaded successfully."}

        except Exception as e:
            return {"success": False, "message": "Error occurred.", "error": str(e)}

    
    @http.route('/api/document', auth="public", methods=['POST'], type="json", cors="*")
    def document(self, user_id=None, token=None, doc_id=None):
        try:
            user = request.env['res.users'].sudo().search([('id', '=', user_id)], limit=1)
            if not user:
                return {"success": False, "message": "User not found"}

            if user.token != token:
                return {"success": False, "message": "Invalid token"}

          
            document = request.env['res.users.docs.kyc'].sudo().search([
                ('id', '=', doc_id), ('user_id', '=', user.id)
            ], limit=1)
            model_name = 'res.users.docs.kyc'

           
            if not document:
                document = request.env['res.users.docs'].sudo().search([
                    ('id', '=', doc_id), ('user_id', '=', user.id)
                ], limit=1)
                model_name = 'res.users.docs'

            if not document:
                return {"success": False, "message": "Document not found"}

            return {
                "success": True,
                "message": "Document fetched successfully",
                "data": {
                    "doc_id": document.id,
                    "doc_name": document.doc_name,
                    "document": f"/web/image?model={model_name}&id={document.id}&field=document",
                    "doc_binary": document.document  
                }
            }

        except Exception as e:
            return {"success": False, "message": str(e)}


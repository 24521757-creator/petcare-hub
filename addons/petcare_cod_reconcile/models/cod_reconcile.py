from odoo import _, fields, models


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    cod_receipt_invoice_id = fields.Many2one('account.move', copy=False, readonly=True, ondelete='restrict')
    cod_receipt_payment_ids = fields.Many2many('account.payment', copy=False, readonly=True)


class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'

    def _create_payments(self):
        invoices = self.line_ids.move_id.filtered(lambda m: m.move_type == 'out_invoice')
        payments = super()._create_payments()
        # Only synchronize an unambiguous, fully paid cash invoice for one COD order.
        if len(invoices) != 1 or len(payments) != 1:
            return payments
        invoice, payment = invoices.sudo(), payments.sudo()
        order = invoice.invoice_line_ids.sale_line_ids.order_id
        receipts = invoice.reconciled_payment_ids
        if (len(order) != 1 or order.state != 'sale' or invoice.state != 'posted'
                or invoice.payment_state != 'paid' or not invoice.currency_id.is_zero(invoice.amount_residual)
                or payment.journal_id.type != 'cash' or payment.payment_type != 'inbound'
                or payment.state != 'paid' or payment.currency_id != invoice.currency_id
                or payment not in receipts
                or any(p.state != 'paid' or p.payment_type != 'inbound'
                       or p.journal_id.type != 'cash' or p.currency_id != invoice.currency_id
                       or p.invoice_ids != invoice for p in receipts)
                or invoice.currency_id.compare_amounts(sum(receipts.mapped('amount')), invoice.amount_total)
                or invoice.currency_id.compare_amounts(order.amount_total, invoice.amount_total)
                or order.invoice_ids.filtered(lambda m: m.state != 'cancel' and m.move_type in ('out_invoice', 'out_refund')) != invoice):
            return payments
        transactions = order.transaction_ids.filtered(lambda t: t.state not in ('cancel', 'error'))
        if len(transactions) != 1:
            return payments
        tx = transactions.sudo()
        self.env.cr.execute('SELECT id FROM payment_transaction WHERE id = %s FOR UPDATE', [tx.id])
        tx.invalidate_recordset(['state', 'cod_receipt_invoice_id', 'cod_receipt_payment_ids'])
        if (tx.state != 'pending' or tx.provider_id.code != 'custom'
                or tx.provider_id.custom_mode != 'cash_on_delivery'
                or len(tx.sale_order_ids) != 1 or tx.sale_order_ids != order
                or tx.currency_id != invoice.currency_id
                or invoice.currency_id.compare_amounts(tx.amount, invoice.amount_total)):
            return payments
        tx._set_done(state_message=_('Đã thu đủ COD bằng tiền mặt.'))
        # The sale and invoice are already processed; avoid generating a second payment.
        tx.write({'is_post_processed': True, 'cod_receipt_invoice_id': invoice.id,
                  'cod_receipt_payment_ids': [(6, 0, receipts.ids)]})
        return payments


class AccountPartialReconcile(models.Model):
    _inherit = 'account.partial.reconcile'

    def unlink(self):
        pairs = [set((partial.debit_move_id.move_id | partial.credit_move_id.move_id).ids)
                 for partial in self]
        moves = (self.debit_move_id | self.credit_move_id).move_id
        txs = self.env['payment.transaction'].sudo().search([
            ('state', '=', 'done'), ('cod_receipt_invoice_id', 'in', moves.ids),
            ('cod_receipt_payment_ids', '!=', False),
        ]).filtered(lambda t: any(t.cod_receipt_invoice_id.id in pair
                                  and bool(set(t.cod_receipt_payment_ids.move_id.ids) & pair)
                                  for pair in pairs))
        result = super().unlink()
        for tx in txs:
            tx._set_pending(state_message=_('Đã hủy đối soát khoản thu COD.'), extra_allowed_states=('done',))
            tx.write({'is_post_processed': True, 'cod_receipt_invoice_id': False,
                      'cod_receipt_payment_ids': [(5, 0, 0)]})
        return result

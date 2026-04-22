from odoo import models, fields, api, exceptions
from odoo.exceptions import ValidationError
from odoo.fields import Date


class TypePayment(models.Model):
    _name = 'reglements.paiement_type'
    _rec_name = 'name'

    name = fields.Char('Type de paiement')
    paiements_ids = fields.One2many(comodel_name='reglements.paiement', inverse_name='payment_id')


class Paiement(models.Model):
    _name = 'reglements.paiement'
    _order = 'mois_id, reste desc'
    _sql_constraints = [
        ('ref_unique',
         'unique (numero)',
         'numéro doit etre unique'),
        ('mois_unique',
         'unique (inscription_id, mois_id)',
         'vous avez déja payé ce mois!')
    ]
    # spécifier le statut du paiement
    @api.one
    @api.depends('Montant_remise', 'paye')
    def get_Payments_reste(self):
        self.ensure_one()
        res = self.Montant_remise - self.paye
        self.reste = res
        if self.reste == 0:
            return self.write({'state': 'l3'})
        else:
            return self.write({'state': 'l2'})

    # calculter frais de transport avec remise
    @api.depends('frais2', 'is_transport')
    def get_Remise_transport(self):
        for rec in self:
            if not rec.is_transport:
                rec.frais2 = 0
            res = rec.frais2 * (1 - (rec.remise_transp / 100))
            rec.Montant_tranp_remise = res

    # calculer le montant final
    @api.one
    @api.depends('m_scolrite', 'Montant_tranp_remise', 'frais_divert')
    def get_final_price(self):
        res = self.m_scolrite + self.Montant_tranp_remise + self.frais_divert
        self.Montant_remise = res

    reglement_id = fields.Many2one(comodel_name='reglements.reglement')
    inscription_id = fields.Many2one(related='reglement_id.inscription_id')
    eleve_id = fields.Many2one(related='inscription_id.eleve_id')
    state = fields.Selection([('l1', 'Brouillon'), ('l2', 'Ouvert'), ('l3', 'Payé'), ],
                             readonly=True, default='l1', string='Statut')
    numero = fields.Integer('Numéro',  default=lambda self: self.env['ir.sequence'].next_by_code('increment_field'))
    date_payement = fields.Date('Date de paiement', required=True, default=lambda self: fields.date.today())
    mois_id = fields.Many2one(comodel_name='inscriptions.mois')
    payment_id = fields.Many2one(comodel_name='reglements.paiement_type', string='mode de paiement')
    type = fields.Char(related='payment_id.name')
    numero_compte = fields.Char('Numéro(chèque/Virement N°)')
    emetteur = fields.Char('Emetteur(chèque/Virement N°)')
    compte = fields.Many2one('res.partner.bank', 'Compte Bancaire')
    banque = fields.Many2one('res.bank')
    date_encaiss = fields.Date('Date d\'encaissement')
    is_transport = fields.Boolean('Transport')
    bus_id = fields.Many2one(comodel_name='transport.bus')
    currency_id = fields.Many2one('res.currency', string='Devise',
                                  default=lambda self: self.env.user.company_id.currency_id)
    date_due = fields.Date(string='Date d\'échéance')
    frais2 = fields.Monetary(related='bus_id.frais')
    remise_transp = fields.Float(related='eleve_id.remise2')
    Montant_tranp_remise = fields.Float('transport Remise', compute=get_Remise_transport)
    m_scolrite = fields.Monetary('Frais Scolarité', related='inscription_id.Montant')
    Montant_remise = fields.Float('Montant Final', compute=get_final_price, store=True)
    commentaires = fields.Text('Commentaires')
    is_divert = fields.Boolean('Divertissement')
    frais_divert = fields.Monetary('Frais de Divertissement')
    paye = fields.Monetary('Montant payé')
    reste = fields.Monetary('Montant reste', compute=get_Payments_reste)
    periode = fields.Integer(compute='check_date_echeance')

    # définir nom de l'enregistrement
    @api.multi
    def name_get(self):
        result = []
        for pai in self:
            name = ' [paiement] ' + pai.reglement_id.reference
            result.append((pai.id, name))
        return result

    # contrainte sur la date d'échéance'
    @api.onchange('date_due', 'periode')
    @api.model
    def onchange_template_id(self):
        res = {}
        if self.periode > 0 and self.reste > 0.0:
            raise exceptions.ValidationError('Date d\'échéance est raté')
        if res:
            return res

    @api.one
    @api.depends('date_due', 'reste')
    def check_date_echeance(self):
        if self.date_due:
            diff = Date.today() - self.date_due
            self.periode = diff.days

    # récupérer les mois d'une année
    @api.onchange('annee_scolaire_id')
    def onchange_month_id(self):
        for anne in self:
            return {'domain': {'mois_id': [('year_id', '=', anne.annee_scolaire_id.id)]}}

    # récupérer les inscriptions d'une année
    @api.onchange('annee_scolaire_id')
    def onchange_inscrip_id(self):
        for anne in self:
            return {'domain': {'inscription_id': [('annee_scolaire_id', '=', anne.annee_scolaire_id.id)]}}

    @api.onchange('inscription_id', 'payment_id')
    def onchange_inscrip_eleve_id(self):
        self.compte = self.inscription_id.compte_id


class MoisInherit(models.Model):
    _inherit = 'inscriptions.mois'

    paiements_ids = fields.One2many(comodel_name='reglements.paiement', inverse_name='mois_id')


class BusInherit(models.Model):
    _inherit = 'transport.bus'

    paiement_ids = fields.One2many(comodel_name='reglements.paiement', inverse_name='bus_id',
                                   string='List des inscriptions')

    # récupérer les inscriptions du bus
    @api.multi
    def open_inscriptions(self):
        return {
            'name': 'Inscriptions',
            'domain': [('bus_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'reglements.paiement',
            'view_id': False,
            'view_mode': 'tree',
            'type': 'ir.actions.act_window',
        }
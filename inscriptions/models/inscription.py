from odoo import models, fields, api,  exceptions


class inscriptionsInscription(models.Model):
    _name = 'inscriptions.inscription'
    _rec_name = 'eleve_id'
    _order = 'annee_scolaire_id'
    _sql_constraints = [
                  ('ligne_unique', 'unique (annee_scolaire_id, eleve_id)',
                   'vous etes déja inscrit à cette année!')
                ]

    @api.one
    @api.depends('frais1','remise_inscr')
    def get_Remise_inscription(self):
        res = self.frais1 * (1 - (self.remise_inscr/100))
        self.Montant_inscr_remise = res

    @api.one
    @api.depends('classe_id', 'divers', 'assurance')
    def get_montant(self):
        self.Montant = self.Montant_inscr_remise + self.divers + self.assurance

    date_inscription = fields.Datetime('Date d\'inscription', required=True, default=lambda self: fields.datetime.now())
    annee_scolaire_id = fields.Many2one(comodel_name='inscriptions.anneescolaire')
    annee = fields.Char(related='annee_scolaire_id.annee', string="Année")
    code = fields.Char('Numéro d\'inscription', required=True, default=lambda self: self.env['ir.sequence'].next_by_code('increment_field'))
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    niveau = fields.Char(related='niveau_id.niv_name', string="niveau")
    classe_id = fields.Many2one(comodel_name='inscriptions.classe')
    eleve_id = fields.Many2one(comodel_name='inscriptions.eleve')
    photo = fields.Binary(related='eleve_id.photo')
    frais1 = fields.Monetary(related='classe_id.frais')
    remise_inscr = fields.Float(related='eleve_id.remise')
    Montant_inscr_remise = fields.Float('Inscription Remise', compute=get_Remise_inscription)
    filiere_id = fields.Many2one(comodel_name='inscriptions.filiere')
    groupe_id = fields.Many2one(comodel_name='inscriptions.groupe')
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.user.company_id.currency_id, string="Devise")
    company_id = fields.Many2one(comodel_name='res.company', default=lambda self: self.env.user.company_id)
    divers = fields.Monetary('Frais d\'inscription')
    assurance = fields.Monetary('Assurance')
    Montant = fields.Monetary('Montant Total ', compute=get_montant)
    inscriptions_ids = fields.One2many(related='eleve_id.inscriptions_ids')
    matieres_ids = fields.Many2many(related='filiere_id.matieres_ids')
    matieres_ids2 = fields.Many2many(related='classe_id.matieres_ids')
    absences_ids = fields.One2many(comodel_name='inscriptions.absence', inverse_name='inscription_id')
    nombre_absences = fields.Integer(compute='get_total_time')
    compte_id = fields.Many2one(related='eleve_id.parent_id.compte')

    @api.depends('absences_ids')
    def get_total_time(self):
        self.nombre_absences = len(self.absences_ids)

    @api.onchange('niveau_id')
    def onchange_classe_id(self):
        for niv in self:
            return {'domain': {'classe_id': [('niveau_id', '=', niv.niveau_id.id)]}}

    @api.onchange('classe_id', 'filiere_id')
    def onchange_groupe_id(self):
        if self.niveau != 'Lycée':
            for clss in self:
                return {'domain': {'groupe_id': [('classe_id', '=', clss.classe_id.id)]}}
        if self.niveau == 'Lycée':
            for fil in self:
                return {'domain': {'groupe_id': [('filiere_id', '=', fil.filiere_id.id)]}}

    @api.onchange('classe_id')
    def onchange_filiere_id(self):
        for fil in self:
            return {'domain': {'filiere_id': [('classe_id', '=', fil.classe_id.id)]}}

    @api.multi
    def nouvel_inscription(self):
        self.ensure_one()
        ctx = {
            'default_model': 'inscriptions.inscription',
            'default_eleve_id': self.eleve_id.id,
            'default_composition_model': 'comment',
        }
        return {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'inscriptions.inscription',
            'target': 'new',
            'context': ctx,
        }




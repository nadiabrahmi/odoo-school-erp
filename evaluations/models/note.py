from odoo import models, fields, api, exceptions


class Note(models.Model):
    _name = 'evaluations.note'
    _rec_name = 'eleve_id'
    _sql_constraints = [
        ('eval_unique', 'unique (eleve_id, evaluation_id)',
         'vous avez déjà noté cette élève dans cette évaluation')
    ]

    classe_id = fields.Many2one(comodel_name='inscriptions.classe')
    evaluation_id = fields.Many2one(comodel_name='evaluations.evaluation', domain="[('matiere_id', '=', matiere_id)]")
    eleve_id = fields.Many2one(comodel_name='inscriptions.inscription')
    type = fields.Selection([('Controle', 'Contrôle continu'), ('Examen', 'Examen')], required=True)
    matiere_id = fields.Many2one(comodel_name='inscriptions.matieres')
    examen_id = fields.Many2one(comodel_name='evaluations.examen',
                                domain="[('matiere_id', '=', matiere_id), ('classe', '=', classe_id)]")
    semestre = fields.Many2one(related='evaluation_id.semestre_id')
    note = fields.Float('Note')
    coefficient = fields.Integer(related='evaluation_id.coefficient')
    coef_exam = fields.Integer(related='examen_id.coefficient')
    note_coefficient = fields.Float(compute='get_note_coef')

    # récupérer les élèves d'un groupe dans la meme année scolaire
    @api.onchange('type')
    def onchange_type_id(self):
        for fil in self:
            if fil.type == 'Controle':
                return {'domain': {'eleve_id': [('annee_scolaire_id', '=', fil.evaluation_id.annee_scolaire_id.id),
                                                ('groupe_id', '=', fil.evaluation_id.groupe.id)]}}
            else:
                return {'domain': {'eleve_id': [('annee_scolaire_id', '=', fil.examen_id.annee_scolaire_id.id),
                                                ('classe_id', '=', fil.examen_id.classe.id)]}}

    @api.onchange('type')
    def depends_type(self):
        if self.type == 'Controle':
            self.matiere_id = self.evaluation_id.matiere_id.id
            self.classe_id = self.evaluation_id.classe.id
        else:
            self.matiere_id = self.examen_id.matiere_id.id
            self.classe_id = self.examen_id.classe.id

    # calculer la note * coefficient
    @api.one
    @api.depends('note', 'coefficient')
    def get_note_coef(self):
        if self.type == 'Controle':
            self.note_coefficient = self.coefficient * self.note
        else:
            self.note_coefficient = self.coef_exam * self.note

    # boutton créer résultat dans une matière
    @api.multi
    def create_result(self):
        self.ensure_one()
        if self.evaluation_id:
            ctx = {
                'default_model': 'evaluations.resultat',
                'default_eleve_id': self.eleve_id.id,
                'default_matiere_id': self.matiere_id.id,
                'default_semestre_id': self.semestre.id,
                'default_annee_scolaire_id': self.evaluation_id.annee_scolaire_id.id,
                'default_coefficient': self.coefficient,
                'default_composition_model': 'comment',
            }
        return {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'evaluations.resultat',
            'target': 'new',
            'context': ctx,
        }


class InscriptionInherit(models.Model):
    _inherit = 'inscriptions.inscription'

    notes_ids = fields.One2many(comodel_name='evaluations.note', inverse_name='eleve_id')
    resultats_ids = fields.One2many(comodel_name='evaluations.resultat', inverse_name='eleve_id')

    # ouvrir les notes de l'élève
    @api.multi
    def open_note(self):
        return {
            'name': 'Notes',
            'domain': [('eleve_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'evaluations.note',
            'view_id': False,
            'view_mode': 'tree',
            'type': 'ir.actions.act_window',
        }


class Resultas(models.Model):
    _name = 'evaluations.resultat'
    _sql_constraints = [
        ('res_unique', 'unique (semestre_id, matiere_id, eleve_id)',
         'vous avez déjà évaluer cette élève dans cette matière')
    ]

    # calculer la note avec coefficient
    @api.one
    @api.depends('coefficient', 'note_final')
    def get_note_coeff(self):
        self.note_coefficient = self.coefficient * self.note_final

    eleve_id = fields.Many2one(comodel_name='inscriptions.inscription', required=True)
    matiere_id = fields.Many2one(comodel_name='inscriptions.matieres', required=True)
    semestre_id = fields.Many2one(comodel_name='inscriptions.semsetre')
    annee_scolaire_id = fields.Many2one(comodel_name='inscriptions.anneescolaire')
    remarque = fields.Text('Remarques')
    coefficient = fields.Integer('Coefficient')
    note_final = fields.Float(compute='get_note_eval')
    note_coefficient = fields.Float('Note avec Coefficient', compute=get_note_coeff, digits=(12, 2))

    # rechercher les notes de l'élève dans la meme matière, année, semestre
    @api.one
    @api.depends('eleve_id', 'matiere_id', 'annee_scolaire_id')
    def get_note_eval(self):
        som = 0
        notes_rec = self.env['evaluations.note'].search([('eleve_id', '=', self.eleve_id.id),
                                                         ('matiere_id', '=', self.matiere_id.id),
                                                         ('semestre', '=', self.semestre_id.id),
                                                         ('evaluation_id.annee_scolaire_id', '=',
                                                          self.annee_scolaire_id.id)])
        if notes_rec:
            for rec in notes_rec:
                som = som + rec.note
            self.note_final = som / len(notes_rec)

    # nom de l'enregistrement
    @api.multi
    def name_get(self):
        result = []
        for res in self:
            name = '[' + res.matiere_id.mat_name + ']' + res.eleve_id.eleve_id.nom_complet
            result.append((res.id, name))
        return result

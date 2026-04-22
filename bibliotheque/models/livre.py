# -*- coding: utf-8 -*-

from odoo import models, fields, api, exceptions


class bibliotheque(models.Model):
    _name = 'bibliotheque.livre'
    _inherit = 'mail.thread'
    _rec_name = 'titre'

    photo = fields.Binary("Image", attachment=True, store=True)
    titre = fields.Char('Titre')
    type = fields.Selection([('Livre', 'Livre'), ('Histoire', 'Histoire'),
                            ('Magazine', 'Magazine'), ('Roman', 'Roman'),
                            ('Dictionnaire', 'Dictionnaire'), ('Autres', 'Autres')])
    code = fields.Char('Code')
    nb_page = fields.Integer('Nombre de page')
    quantite = fields.Integer('Quantité')
    quantite_dispo = fields.Integer('Quantité disponible', compute='get_number_book_dispo')
    description = fields.Text()
    auteur = fields.Char('Auteur')
    date_edition = fields.Char('Date Edition')
    categorie_id = fields.Many2one(comodel_name='bibliotheque.categorie')
    emprunteurs_ids = fields.One2many(comodel_name='bibliotheque.emprunte', inverse_name='livre_id')
    somme_livres_adhere = fields.Integer(compute='get_number_book_adh')

    # vérifier si la quantité est epuisé
    @api.one
    @api.constrains('emprunteurs_ids')
    def check_emprunte(self):
        if self.quantite_dispo == -1:
            raise exceptions.ValidationError('quantité épuisé !!')

    # calculer nombre de livres disponibless
    def get_number_book_dispo(self):
        self.quantite_dispo = self.quantite - len(self.emprunteurs_ids) + self.somme_livres_adhere

    # calculer nombre de livres retourné
    def get_number_book_adh(self):
        som = 0
        for rec in self.emprunteurs_ids:
            if rec.is_adhere:
                som = som + 1
        self.somme_livres_adhere = som






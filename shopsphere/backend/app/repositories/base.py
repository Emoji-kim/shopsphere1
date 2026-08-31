from app.extensions import db


class BaseRepository:
    """
    Generic CRUD a module's repository.py extends, e.g.:

        class ProductRepository(BaseRepository):
            model = Product

    Handles the common cases; anything model-specific (filters, atomic
    updates) is added as extra methods on the subclass, not here.
    """

    model = None  # set by subclass

    @classmethod
    def get_by_id(cls, id_):
        return db.session.get(cls.model, id_)

    @classmethod
    def create(cls, instance):
        db.session.add(instance)
        db.session.commit()
        return instance

    @classmethod
    def update(cls, instance, **fields):
        for key, value in fields.items():
            setattr(instance, key, value)
        db.session.commit()
        return instance

    @classmethod
    def delete(cls, instance):
        db.session.delete(instance)
        db.session.commit()

    @classmethod
    def paginate(cls, query, page=1, per_page=20):
        return query.paginate(page=page, per_page=per_page, error_out=False)

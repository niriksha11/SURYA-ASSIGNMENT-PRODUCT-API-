from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# =========================
# Database Configuration
# =========================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///products.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# =========================
# Database Models
# =========================
class Brand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    year_founded = db.Column(db.Integer, nullable=False)
    address = db.Column(db.String(255), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(100), nullable=False)
    brand_id = db.Column(db.Integer, db.ForeignKey('brand.id'), nullable=False)
    category_name = db.Column(db.String(100), nullable=False)
    description_text = db.Column(db.String(255))
    price = db.Column(db.Float)
    currency = db.Column(db.String(10))
    processor = db.Column(db.String(50))
    memory = db.Column(db.String(50))
    release_date = db.Column(db.String(50))
    average_rating = db.Column(db.Float)
    rating_count = db.Column(db.Integer)

    brand = db.relationship('Brand', backref=db.backref('products', lazy=True))

# =========================
# Seed Data
# =========================
with app.app_context():
    db.create_all()
    if not Brand.query.first():
        brand1 = Brand(name="Quantum", year_founded=2010,
                       address="123 Innovation Drive, Sanjose, California, 95113, USA")
        brand2 = Brand(name="Stellar", year_founded=2015,
                       address="456 Tech Avenue, Silicon Valley, California, 94025, USA")
        db.session.add_all([brand1, brand2])
        db.session.commit()

        product1 = Product(
            product_name="Laptop X1", brand_id=brand1.id, category_name="Electronics",
            description_text="High performance laptop", price=1200.0, currency="USD",
            processor="Intel i7", memory="16GB", release_date="2025-01-10",
            average_rating=4.5, rating_count=150
        )
        product2 = Product(
            product_name="Laptop Y2", brand_id=brand2.id, category_name="Electronics",
            description_text="Lightweight laptop", price=1000.0, currency="USD",
            processor="Intel i5", memory="8GB", release_date="2025-02-15",
            average_rating=4.0, rating_count=80
        )
        db.session.add_all([product1, product2])
        db.session.commit()

# =========================
# Helper Function
# =========================
def get_filtered_products(start_date=None, end_date=None, brand_list=None):
    products = Product.query.all()
    filtered = []

    for p in products:
        rd = datetime.strptime(p.release_date, "%Y-%m-%d")
        keep = True
        # Date filters
        if start_date:
            sd = datetime.strptime(start_date, "%Y-%m-%d")
            if rd < sd:
                keep = False
        if end_date:
            ed = datetime.strptime(end_date, "%Y-%m-%d")
            if rd > ed:
                keep = False
        # Brand filter
        if brand_list and p.brand.name not in brand_list:
            keep = False

        if keep:
            filtered.append({
                "product_id": p.id,
                "product_name": p.product_name,
                "brand_name": p.brand.name,
                "category_name": p.category_name,
                "description_text": p.description_text,
                "price": p.price,
                "currency": p.currency,
                "processor": p.processor,
                "memory": p.memory,
                "release_date": p.release_date,
                "average_rating": p.average_rating,
                "rating_count": p.rating_count
            })
    return filtered

# =========================
# Step 1: Hardcoded cards
# =========================
@app.route('/step1', methods=['GET'])
def step1():
    data = [
        {"title": "Total Orders", "value": 862, "timestamp": 1754476592000},
        {"title": "Ordered Items This Week", "value": 156, "timestamp": 1754641532000},
        {"title": "Return Orders", "value": 12, "timestamp": 1754562992000},
        {"title": "Fulfilled Orders This Week", "value": 124, "timestamp": 1754627132000}
    ]
    return jsonify(data)

# =========================
# Step 2: Date filters
# =========================
@app.route('/step2', methods=['GET'])
def step2():
    start_date = request.args.get('release_date_start')
    end_date = request.args.get('release_date_end')
    try:
        filtered = get_filtered_products(start_date=start_date, end_date=end_date)
        return jsonify(filtered)
    except ValueError:
        return jsonify({"error": "Invalid date format"}), 400

# =========================
# Step 3: Brand filter
# =========================
@app.route('/step3', methods=['GET'])
def step3():
    start_date = request.args.get('release_date_start')
    end_date = request.args.get('release_date_end')
    brands = request.args.get('brands')
    brand_list = [b.strip() for b in brands.split(',')] if brands else None
    try:
        filtered = get_filtered_products(start_date=start_date, end_date=end_date, brand_list=brand_list)
        return jsonify(filtered)
    except ValueError:
        return jsonify({"error": "Invalid parameter"}), 400

# =========================
# Step 4: Pagination
# =========================
@app.route('/step4', methods=['GET'])
def step4():
    start_date = request.args.get('release_date_start')
    end_date = request.args.get('release_date_end')
    brands = request.args.get('brands')
    page_size = request.args.get('page_size')
    page_number = request.args.get('page_number')

    if not page_size or not page_number:
        return jsonify({"error": "page_size and page_number required"}), 400

    try:
        page_size = int(page_size)
        page_number = int(page_number)
    except:
        return jsonify({"error": "Invalid pagination parameters"}), 400

    brand_list = [b.strip() for b in brands.split(',')] if brands else None
    filtered = get_filtered_products(start_date=start_date, end_date=end_date, brand_list=brand_list)

    start = (page_number - 1) * page_size
    end = start + page_size
    return jsonify(filtered[start:end])

# =========================
# Step 5: Pagination optional
# =========================
@app.route('/step5', methods=['GET'])
def step5():
    start_date = request.args.get('release_date_start')
    end_date = request.args.get('release_date_end')
    brands = request.args.get('brands')
    page_size = request.args.get('page_size')
    page_number = request.args.get('page_number')

    brand_list = [b.strip() for b in brands.split(',')] if brands else None
    filtered = get_filtered_products(start_date=start_date, end_date=end_date, brand_list=brand_list)

    if page_size and page_number:
        try:
            page_size = int(page_size)
            page_number = int(page_number)
            start = (page_number - 1) * page_size
            end = start + page_size
            filtered = filtered[start:end]
        except:
            return jsonify({"error": "Invalid pagination parameters"}), 400

    return jsonify(filtered)

# =========================
# Step 6: Full DB response with brand object
# =========================
@app.route('/step6', methods=['GET'])
def step6():
    start_date = request.args.get('release_date_start')
    end_date = request.args.get('release_date_end')
    brands = request.args.get('brands')
    page_size = request.args.get('page_size')
    page_number = request.args.get('page_number')

    brand_list = [b.strip() for b in brands.split(',')] if brands else None
    filtered = get_filtered_products(start_date=start_date, end_date=end_date, brand_list=brand_list)

    if page_size and page_number:
        try:
            page_size = int(page_size)
            page_number = int(page_number)
            start = (page_number - 1) * page_size
            end = start + page_size
            filtered = filtered[start:end]
        except:
            return jsonify({"error": "Invalid pagination parameters"}), 400

    # Build full response with brand object
    full_response = []
    for p in filtered:
        product_obj = Product.query.get(p["product_id"])
        brand_obj = product_obj.brand
        full_response.append({
            "product_id": product_obj.id,
            "product_name": product_obj.product_name,
            "brand": {
                "name": brand_obj.name,
                "year_founded": brand_obj.year_founded,
                "company_age": datetime.now().year - brand_obj.year_founded,
                "address": brand_obj.address
            },
            "category_name": product_obj.category_name,
            "description_text": product_obj.description_text,
            "price": product_obj.price,
            "currency": product_obj.currency,
            "processor": product_obj.processor,
            "memory": product_obj.memory,
            "release_date": product_obj.release_date,
            "average_rating": product_obj.average_rating,
            "rating_count": product_obj.rating_count
        })
    return jsonify(full_response)

# =========================
# Step 7: CRUD APIs
# =========================
@app.route('/step7/create', methods=['POST'])
def create_product():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON data"}), 400

    try:
        brand_data = data['brand']
        brand_obj = Brand.query.filter_by(name=brand_data['name']).first()
        if not brand_obj:
            brand_obj = Brand(
                name=brand_data['name'],
                year_founded=int(brand_data['year_founded']),
                address=brand_data['address']
            )
            db.session.add(brand_obj)
            db.session.commit()

        product = Product(
            product_name=data['product_name'],
            brand_id=brand_obj.id,
            category_name=data.get('category_name', ''),
            description_text=data.get('description_text', ''),
            price=float(data.get('price', 0)),
            currency=data.get('currency', ''),
            processor=data.get('processor', ''),
            memory=data.get('memory', ''),
            release_date=data.get('release_date', ''),
            average_rating=float(data.get('average_rating', 0)),
            rating_count=int(data.get('rating_count', 0))
        )
        db.session.add(product)
        db.session.commit()
        return jsonify({"message": "Product created", "product_id": product.id}), 201

    except KeyError as e:
        return jsonify({"error": f"Missing field {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/step7/update/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON data"}), 400

    try:
        brand_data = data.get('brand')
        if brand_data:
            brand_obj = Brand.query.filter_by(name=brand_data['name']).first()
            if not brand_obj:
                brand_obj = Brand(
                    name=brand_data['name'],
                    year_founded=int(brand_data['year_founded']),
                    address=brand_data['address']
                )
                db.session.add(brand_obj)
                db.session.commit()
            product.brand_id = brand_obj.id

        product.product_name = data.get('product_name', product.product_name)
        product.category_name = data.get('category_name', product.category_name)
        product.description_text = data.get('description_text', product.description_text)
        product.price = float(data.get('price', product.price))
        product.currency = data.get('currency', product.currency)
        product.processor = data.get('processor', product.processor)
        product.memory = data.get('memory', product.memory)
        product.release_date = data.get('release_date', product.release_date)
        product.average_rating = float(data.get('average_rating', product.average_rating))
        product.rating_count = int(data.get('rating_count', product.rating_count))

        db.session.commit()
        return jsonify({"message": "Product updated"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/step7/delete/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    try:
        db.session.delete(product)
        db.session.commit()
        return jsonify({"message": "Product deleted"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =========================
# Run the app
# =========================
if __name__ == '__main__':
    app.run(debug=True)

# Copyright 2016, 2023 John J. Rofrano. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Test cases for Product Model

Test cases can be run with:
    nosetests
    coverage report -m

While debugging just these tests it's convenient to use this:
    nosetests --stop tests/test_models.py:TestProductModel

"""
import os
import logging
import unittest
from decimal import Decimal
from service.models import Product, Category, db, DataValidationError
from service import app
from tests.factories import ProductFactory

DATABASE_URI = os.getenv(
    "DATABASE_URI", "postgresql://postgres:postgres@localhost:5432/postgres"
)


######################################################################
#  P R O D U C T   M O D E L   T E S T   C A S E S
######################################################################
# pylint: disable=too-many-public-methods
class TestProductModel(unittest.TestCase):
    """Test Cases for Product Model"""

    @classmethod
    def setUpClass(cls):
        """This runs once before the entire test suite"""
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        Product.init_db(app)

    @classmethod
    def tearDownClass(cls):
        """This runs once after the entire test suite"""
        db.session.close()

    def setUp(self):
        """This runs before each test"""
        db.session.query(Product).delete()  # clean up the last tests
        db.session.commit()

    def tearDown(self):
        """This runs after each test"""
        db.session.remove()

    ######################################################################
    #  T E S T   C A S E S
    ######################################################################

    def test_create_a_product(self):
        """It should Create a product and assert that it exists"""
        product = Product(name="Fedora", description="A red hat", price=12.50, available=True, category=Category.CLOTHS)
        self.assertEqual(str(product), "<Product Fedora id=[None]>")
        self.assertTrue(product is not None)
        self.assertEqual(product.id, None)
        self.assertEqual(product.name, "Fedora")
        self.assertEqual(product.description, "A red hat")
        self.assertEqual(product.available, True)
        self.assertEqual(product.price, 12.50)
        self.assertEqual(product.category, Category.CLOTHS)

    def test_add_a_product(self):
        """It should Create a product and add it to the database"""
        products = Product.all()
        self.assertEqual(products, [])
        product = ProductFactory()
        product.id = None
        product.create()
        # Assert that it was assigned an id and shows up in the database
        self.assertIsNotNone(product.id)
        products = Product.all()
        self.assertEqual(len(products), 1)
        # Check that it matches the original product
        new_product = products[0]
        self.assertEqual(new_product.name, product.name)
        self.assertEqual(new_product.description, product.description)
        self.assertEqual(Decimal(new_product.price), product.price)
        self.assertEqual(new_product.available, product.available)
        self.assertEqual(new_product.category, product.category)

    def test_read_a_product(self):
        """ It should Read a Product """
        # Create a Product object using the ProductFactory
        product = ProductFactory()
        # Add a log message displaying the product for debugging errors
        app.logger.debug(product)
        # Set the ID of the product object to None
        product.id = None
        # and then create the product
        product.create()
        # Assert that the product ID is not None
        self.assertIsNotNone(product.id)
        # Fetch the product back from the database
        found_product = Product.find(product.id)
        # Assert the properties of the found product are correct
        self.assertEqual(found_product.id, product.id)
        self.assertEqual(found_product.name, product.name)
        self.assertEqual(found_product.description, product.description)
        self.assertEqual(found_product.price, product.price)
        self.assertEqual(found_product.available, product.available)
        self.assertEqual(found_product.category, product.category)

    def test_update_a_product(self):
        """ It should Update a Product """
        # Create a Product object using the ProductFactory
        product = ProductFactory()
        # Add a log message displaying the product for debugging errors
        app.logger.debug(product)
        # Set the ID of the product object to None
        product.id = None
        # and create the product
        product.create()
        # Log the product object again after it has been created to verify that
        # the product was created with the desired properties
        app.logger.info(f"Created product: {product}")
        # Update the description property of the product object
        product.description = "Description Updated"
        original_id = product.id
        product.update()
        # Assert that that the id and description properties of the
        # product object have been updated correctly
        self.assertEqual(product.id, original_id)
        self.assertEqual(product.description, "Description Updated")
        # Fetch all products from the database
        products = Product.all()
        # to verify that after updating the product,
        # there is only one product in the system
        self.assertEqual(len(products), 1)
        # Assert that the fetched product has the original id but updated description
        self.assertEqual(products[0].id, original_id)
        self.assertEqual(products[0].description, "Description Updated")

        product.id = None
        with self.assertRaises(DataValidationError):
            product.update()

    def test_delete_a_product(self):
        """ It should Delete a Product """
        # Create a Product object using the ProductFactory
        product = ProductFactory()
        # Self Note: Line below not compulsory, already in .create()
        # but kept for uniformity
        product.id = None
        # and save it to the database
        product.create()
        # Assert that after creating a product and saving it to the database,
        # there is only one product in the system
        self.assertEqual(len(Product.all()), 1)
        # Remove the product from the database
        product.delete()
        # Assert if the product has been successfully deleted from the database
        self.assertEqual(len(Product.all()), 0)

    def test_list_all_products(self):
        """ It should List All Products """
        # Retrieve all products from the database and assign them to the products variable
        products = Product.all()
        # Assert there are no products in the database at the beginning of the test case
        self.assertEqual(len(products), 0)
        # Create five products and save them to the database
        for _ in range(5):
            product = ProductFactory()
            product.id = None
            product.create()
        # Fetching all products from the database again
        products = Product.all()
        # and assert the count is 5
        self.assertEqual(len(products), 5)

    def test_find_by_name(self):
        """ It should Find a Product by Name """
        # Create a batch of 5 Product objects using the ProductFactory
        for _ in range(5):
            product = ProductFactory()
            product.id = None
            # and save them to the database
            product.create()
        # Retrieve the name of the first product in the products list
        products = Product.all()
        first_product_name = products[0].name
        # Count the number of occurrences of the product name in the list
        manual_match = [
            data.name for data in products if first_product_name == data.name
        ]
        manual_count = len(manual_match)
        # Retrieve products from the database that have the specified name
        auto_match = Product.find_by_name(first_product_name)
        # Assert if the count of the found products matches the expected count
        self.assertEqual(auto_match.count(), manual_count)
        # Assert that each product's name matches the expected name
        for found_data in auto_match:
            self.assertEqual(found_data.name, first_product_name)

    def test_find_by_availability(self):
        """ It should Find a Product by Availability """
        # Create a batch of 10 Product objects using the ProductFactory
        for _ in range(10):
            product = ProductFactory()
            product.id = None
            # and save them to the database
            product.create()
        # Retrieve the availability of the first product in the products list
        products = Product.all()
        first_product_available = products[0].available
        # Count the number of occurrences of the product availability in the list
        manual_match = [
            data.available for data in products if first_product_available == data.available
        ]
        manual_count = len(manual_match)
        # Retrieve products from the database that have the specified availability
        auto_match = Product.find_by_availability(first_product_available)
        # Assert if the count of the found products matches the expected count
        self.assertEqual(auto_match.count(), manual_count)
        # Assert that each product's availability matches the expected availability
        for found_data in auto_match:
            self.assertEqual(found_data.available, first_product_available)

    def test_find_by_category(self):
        """ It should Find a product by Category """
        # Create a batch of 10 Product objects using the ProductFactory
        for _ in range(10):
            product = ProductFactory()
            product.id = None
            # and save them to the database
            product.create()
        # Retrieve the category of the first product in the products list
        products = Product.all()
        first_product_category = products[0].category
        # Count the number of occurrences of the product that have the same category in the list
        manual_match = [
            data.category for data in products if first_product_category == data.category
            ]
        manual_count = len(manual_match)
        # Retrieve products from the database that have the specified category
        auto_match = Product.find_by_category(first_product_category)
        # Assert if the count of the found products matches the expected count
        self.assertEqual(auto_match.count(), manual_count)
        # Assert that each product's category matches the expected category
        for found_data in auto_match:
            self.assertEqual(found_data.category, first_product_category)

    def test_deserialize(self):
        """ It should Deserialize a Product from a Dictionary """
        product_attribute_error = Product()
        # Raises AttributeError
        with self.assertRaises(DataValidationError):
            product_attribute_error.deserialize({
                "name": "Fedora",
                "description": "A red hat",
                "price": 12.50,
                "available": True,
                "category": "Category.CLOTHS",
            })

        product_invalid_bool = Product()
        # Raises "Invalid type for boolean [available]: "+ str(type(data["available"]))
        with self.assertRaises(DataValidationError):
            product_invalid_bool.deserialize({
                "name": "Fedora",
                "description": "A red hat",
                "price": 12.50,
                "available": "UNKONWN",
                "category": Category.CLOTHS
            })

        product_type_error = Product()
        # Raises TypeError
        with self.assertRaises(DataValidationError):
            product_type_error.deserialize({
                "name": "Fedora",
                "description": "A red hat",
                "price": "12.50",
                "available": True,
                "category": Category.CLOTHS
            })

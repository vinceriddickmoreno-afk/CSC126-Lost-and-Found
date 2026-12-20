const Item = require('../models/Item');
const path = require('path');
const fs = require('fs');

const PYTHON_CV_URL = 'http://localhost:5001/predict';

exports.getAllItems = async (req, res, next) => {
  try {
    const items = await Item.findAll();
    res.json({ items });
  } catch (err) {
    next(err);
  }
};

exports.createItem = async (req, res, next) => {
  try {
    let { title, description, location, category, status } = req.body;
    let image_url = null;
    let predictions = [];

    if (req.file) {
      const rawImagePath = req.file.path;
      let cvDescription = null;

      console.log('🤖 Calling Python CV Microservice at', PYTHON_CV_URL);

      try {
        const fileBuffer = fs.readFileSync(rawImagePath);
        const formData = new FormData();
        const blob = new Blob([fileBuffer], { type: req.file.mimetype || 'image/jpeg' });
        formData.append('image', blob, req.file.originalname || req.file.filename);

        const response = await fetch(PYTHON_CV_URL, {
          method: 'POST',
          body: formData
        });

        const data = await response.json();

        if (response.ok && data.success) {
          predictions = data.predictions || [];
          cvDescription = data.description || null;

          if (data.image) {
            const base64Data = data.image.replace(/^data:image\/\w+;base64,/, '');
            const processedFilename = `processed-${path.parse(req.file.filename).name}.jpg`;
            const processedImagePath = path.join(__dirname, '..', 'uploads', processedFilename);
            fs.writeFileSync(processedImagePath, Buffer.from(base64Data, 'base64'));
            image_url = `/uploads/${processedFilename}`;
            if (fs.existsSync(rawImagePath)) {
              fs.unlinkSync(rawImagePath);
            }
          } else {
            image_url = `/uploads/${req.file.filename}`;
          }
        } else {
          console.error('Python CV Error:', data.error || `HTTP ${response.status}`);
          image_url = `/uploads/${req.file.filename}`;
        }
      } catch (cvErr) {
        console.error('Python CV Microservice Error:', cvErr.message);
        image_url = `/uploads/${req.file.filename}`;
      }

      if (!description || description.trim() === '') {
        description = cvDescription || 'An item was uploaded.';
      } else if (cvDescription) {
        description = `${description} (${cvDescription})`;
      }
    }

    const item = await Item.create({
      user_id: req.user.id,
      title,
      description,
      location,
      category,
      status,
      image_url
    });

    res.status(201).json({ message: 'Item created and image analyzed', item, predictions });
  } catch (err) {
    next(err);
  }
};

exports.deleteItem = async (req, res, next) => {
  try {
    const itemId = req.params.id;
    const userId = req.user.id;
    const db = require('../config/db');

    const [items] = await db.getPool().query('SELECT * FROM items WHERE id = ?', [itemId]);
    const item = items[0];

    if (!item) return res.status(404).json({ error: 'Item not found' });
    if (item.user_id !== userId && req.user.role !== 'admin') {
      return res.status(403).json({ error: 'You can only delete your own items' });
    }

    await db.getPool().query('DELETE FROM items WHERE id = ?', [itemId]);
    res.json({ message: 'Item deleted' });
  } catch (err) {
    next(err);
  }
};

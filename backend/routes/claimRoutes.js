const express = require('express');
const router = express.Router();
const { createClaim, getMyClaims } = require('../controllers/claimController');
const auth = require('../middleware/auth');

router.post('/', auth, createClaim);
router.get('/mine', auth, getMyClaims);

module.exports = router;

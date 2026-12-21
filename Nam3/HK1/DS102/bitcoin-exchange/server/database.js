const { Sequelize, DataTypes } = require('sequelize');
const path = require('path');

const sequelize = new Sequelize({
  dialect: 'sqlite',
  storage: path.join(__dirname, 'database.sqlite'),
  logging: false
});

const User = sequelize.define('User', {
  username: {
    type: DataTypes.STRING,
    unique: true,
    allowNull: false
  },
  password: {
    type: DataTypes.STRING,
    allowNull: false
  },
  usdBalance: {
    type: DataTypes.FLOAT,
    defaultValue: 100000.0
  },
  btcBalance: {
    type: DataTypes.FLOAT,
    defaultValue: 0.5
  }
});

const Position = sequelize.define('Position', {
  type: {
    type: DataTypes.ENUM('long', 'short'),
    allowNull: false
  },
  entryPrice: {
    type: DataTypes.FLOAT,
    allowNull: false
  },
  amount: {
    type: DataTypes.FLOAT,
    allowNull: false
  },
  leverage: {
    type: DataTypes.INTEGER,
    defaultValue: 1
  },
  liquidationPrice: {
    type: DataTypes.FLOAT,
    allowNull: false
  }
});

User.hasMany(Position);
Position.belongsTo(User);

const initDB = async () => {
  await sequelize.sync();
  console.log('Database synced');
};

module.exports = { sequelize, User, Position, initDB };

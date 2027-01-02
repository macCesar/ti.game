// Install once for all sprites, including Text, before app.js runs.
const Game = require('ti.game');

const THRUST = 1;
const CONTACTS = 2;
const CAR = 4;
const GEARS = 8;
const DYNAMICS = 16;

function readState() {
	const values = this._readStateValues();
	let i = 0;
	const flags = values[i++];
	const state = {};
	state.x = values[i++];
	state.y = values[i++];
	state.rotation = values[i++];
	state.velocityX = values[i++];
	state.velocityY = values[i++];
	state.angularVelocity = values[i++];
	state.frame = values[i++];
	if (flags & THRUST) {
		state.thrust = values[i++];
	}
	if (flags & CONTACTS) {
		state.onGround = values[i++] !== 0;
		state.onWallLeft = values[i++] !== 0;
		state.onWallRight = values[i++] !== 0;
	}
	if (flags & CAR) {
		state.throttle = values[i++];
		state.steering = values[i++];
		state.drifting = values[i++] !== 0;
	}
	if (flags & GEARS) {
		state.gear = values[i++];
		state.engineRpm = values[i++];
	}
	if (flags & DYNAMICS) {
		state.forwardSpeed = values[i++];
		state.lateralSpeed = values[i++];
		state.wheelSpeed = values[i++];
		state.wheelSlip = values[i++];
		state.driftAngle = values[i++];
		state.tractionUsage = values[i++];
		state.effectiveAcceleration = values[i++];
		state.actualSteering = values[i++];
		state.wheelSpinning = values[i++] !== 0;
		state.tractionControlActive = values[i++] !== 0;
	}
	return state;
}

Object.defineProperty(Game.Sprite.prototype, 'readState', { value: readState, configurable: true });

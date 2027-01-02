// Run with require('/read-state')(require('ti.game')) from a Titanium test app.
// Keep these sprites off the scene so scalar reads observe exactly the same state.
module.exports = function (Game) {
	const motion = 'x y rotation velocityX velocityY angularVelocity frame';
	const contacts = ' onGround onWallLeft onWallRight';
	const controls = ' throttle steering drifting';
	const gears = ' gear engineRpm';
	const dynamic = ' forwardSpeed lateralSpeed wheelSpeed wheelSlip driftAngle tractionUsage'
		+ ' effectiveAcceleration actualSteering wheelSpinning tractionControlActive';

	function check(sprite, fields) {
		const result = sprite.readState();
		const keys = (motion + fields).split(' ').sort();
		if (Object.keys(result).sort().join() !== keys.join()) {
			throw new Error('Unexpected fields: ' + Object.keys(result).sort().join());
		}
		for (const key of keys) {
			if (result[key] !== sprite[key]) {
				throw new Error(key + ' differs from scalar getter');
			}
		}
		return result;
	}

	const ship = Game.createSprite({ x: 10, velocityX: 3, thrust: 0 });
	const idle = check(ship, ' thrust');
	ship.thrust = 40;
	ship.velocityX = 0;
	check(ship, ' thrust');
	if (idle.velocityX !== 3 || idle.thrust !== 0) throw new Error('Previous result changed');
	idle.x = 77;
	if (ship.x !== 10) throw new Error('Result modified the sprite');

	const actor = Game.createSprite({ solidWith: ['floor'] });
	check(actor, contacts);
	actor.solidWith = [];
	check(actor, '');
	actor.thrust = 0;
	check(actor, ' thrust');

	const car = Game.createSprite({ carMode: true, steering: -0.25 });
	check(car, controls);
	car.gearSpeeds = [100, 200];
	check(car, controls + gears);
	car.carPhysics = 'dynamic';
	car.solidWith = ['walls'];
	check(car, contacts + controls + gears + dynamic);
	car.carMode = false;
	check(car, contacts);
	car.carMode = true;
	car.gearSpeeds = [];
	check(car, contacts + controls + dynamic);
	car.carPhysics = 'classic';
	check(car, contacts + controls);
};

"""Paint the eight acts. Rehearsal and release share exactly this construction."""

import rails
from tide import paint, sea, sky


def decorate(p, r):
    paint(p)
    from overtone import attach

    attach(p)
    sky(p)
    sea(p)
    rails.make(p, r)
    from escapement import flight, rollers

    rollers(p, r)
    flight(p, r)
    import signalwork

    signalwork.make(p, r)

    import signet

    signet.make(p)

    import farshore

    farshore.coast(p)

    import quay

    quay.quayside(p)

    from tide import velvet

    velvet(p)

    import fleet

    fleet.convoy(p)

    import flood

    flood.make(p)

    import bluehour

    bluehour.make(p)

    import leviathan

    leviathan.pass_by(p)

    import skywell

    skywell.aqueduct(p)
    skywell.gardens(p)

    import turbine

    turbine.machinery(p, r)

    skywell.bloom(p)

    from harmonic import strings

    strings(p, r)

    from interlock import dress

    dress(p, r)

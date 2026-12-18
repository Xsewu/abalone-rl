import{a as t,b as i}from"./chunk-WIJH3ME2.js";var e=class{constructor(){this.distance=0,this.jumperX=0,this.jumperY=0,this.jumperInclineRad=Math.PI/2,this.isMoving=!1,this.isFlying=!1,this.isLanded=!1,this.isCrashed=!1,this.jumperFlightVelocityX=0,this.jumperHeightAboveGround=0,this.jumperFlightVelocityY=0,this.stylePoints=0,this.windPoints=0,this.totalPoints=0,this.wind=0,this.windDirection="left"}},s=class extends t{constructor(){super(...arguments),this.name="skijump",this.author="Marcin Bator",this.state=new e,this.outputSpec=`
    output:
      distance: float, <0, 100>;
      jumperX: float, <0, 600>
      jumperY: float, <0, 600>
      jumperInclineRad: float, <0, PI>
      isMoving: boolean
      isFlying: boolean
      isLanded: boolean
      isCrashed: boolean
      jumperFlightVelocityX: float, <0, inf>
      jumperFlightVelocityY: float, <-inf, inf>
      jumperHeightAboveGround: float, <0, inf>
      stylePoints: int, <0, 20>
      windPoints: float, <-inf, inf>
      totalPoints: float, <0, inf>
      wind: float, <0, 2>
      windDirection: string, 'left' or 'right'
    default values:
      distance: 0;
      jumperX: 0
      jumperY: 0
      jumperFlightVelocityX: 0
      jumperFlightVelocityY: 0
  `,this.players=[new i(0,!0,"Player 1",{space:0,up:0,down:0},{" ":{variableName:"space",pressedValue:1,releasedValue:0},ArrowUp:{variableName:"up",pressedValue:1,releasedValue:0},ArrowDown:{variableName:"down",pressedValue:1,releasedValue:0}},"<space>, <up>, <down>: value of {0, 1}, 0: not pressed, 1: pressed",{start:"[SPACE]",jump:"[SPACE]",land:"[SPACE]",restart:"[SPACE]",rotate_up:"[ARROW_DOWN]",rotate_down:"[ARROW_UP]"})]}};export{e as a,s as b};

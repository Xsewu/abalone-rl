import{a as i,b as t}from"./chunk-WIJH3ME2.js";var e=class{constructor(r){this.tileSize=35,this.speed=3,this.score=0,this.level=1,this.isGameStarted=!1,this.isPowerMode=!1,this.powerModeTimer=0,this.maxPowerModeTime=420,this.enemies=[],this.map=r??[[1,1,1],[1,0,1],[1,1,1]],this.pacmanX=1.5*this.tileSize,this.pacmanY=1.5*this.tileSize,this.enemies=[{x:12.5*this.tileSize,y:9.5*this.tileSize,dirX:1,dirY:0,isVisible:!0,respawnTimer:0,color:"red"},{x:11.5*this.tileSize,y:9.5*this.tileSize,dirX:-1,dirY:0,isVisible:!0,respawnTimer:0,color:"cyan"},{x:11.5*this.tileSize,y:8.5*this.tileSize,dirX:0,dirY:-1,isVisible:!0,respawnTimer:0,color:"pink"},{x:12.5*this.tileSize,y:8.5*this.tileSize,dirX:0,dirY:1,isVisible:!0,respawnTimer:0,color:"orange"}]}},s=class extends i{constructor(){super(...arguments),this.name="pacman",this.author="Norbert Mazur",this.state=new e,this.outputSpec=`
    output:
    pacmanX: float, <0, ${24*this.state.tileSize}>;
    pacmanY: float, <0, ${16*this.state.tileSize}>;
    ghostX: float, <0, ${24*this.state.tileSize}>;
    ghostY: float, <0, ${16*this.state.tileSize}>;
    tileSize: int, <1, 100>;
    speed: float, <1, 10>;
    ghostSpeed: float, <1, 10>;
    score: int, <0, inf>;
    level: int, <1, inf>;
    isGameStarted: boolean;
    isPowerMode: boolean;
    powerModeTimer: int, <0, inf>;
    maxPowerModeTime: int, <1, inf>;
    map: int[${this.state.map.length}][${this.state.map[0].length}] (0: empty, 1: wall, 2: point, 3: superpoint);

  default values:
    pacmanX: ${this.state.pacmanX};
    pacmanY: ${this.state.pacmanY};
    tileSize: ${this.state.tileSize};
    speed: ${this.state.speed};
    score: 0;
    level: 1;
    isGameStarted: false;
    isPowerMode: false;
    powerModeTimer: 0;
    maxPowerModeTime: ${this.state.maxPowerModeTime};
    map: [[...]];
    `,this.players=[new t(0,!0,"Player 1",{move:0},{w:{variableName:"move",pressedValue:3,releasedValue:0},s:{variableName:"move",pressedValue:4,releasedValue:0},a:{variableName:"move",pressedValue:1,releasedValue:0},d:{variableName:"move",pressedValue:2,releasedValue:0},ArrowUp:{variableName:"move",pressedValue:3,releasedValue:0},ArrowDown:{variableName:"move",pressedValue:4,releasedValue:0},ArrowLeft:{variableName:"move",pressedValue:1,releasedValue:0},ArrowRight:{variableName:"move",pressedValue:2,releasedValue:0}},"<move>: value of {0: stop, 1: left, 2: right, 3: up, 4: down}",{up:"[W]/[\u2191]",down:"[S]/[\u2193]",left:"[A]/[\u2190]",right:"[D]/[\u2192]"})]}};export{e as a,s as b};

import{a as i,b as a}from"./chunk-WIJH3ME2.js";var e=class{constructor(){this.playerX=300,this.playerSpeed=8,this.laserX=-1,this.laserY=-1,this.laserSpeed=30,this.difficulty=1,this.alienCount=this.difficulty*5,this.laserWidthPowerupActive=!1,this.modSpeed=8,this.modChance=.2,this.laserAmount=0,this.aliens=[],this.mods=[],this._cols=10,this._spacingX=80,this._spacingY=60,this.alienDirection=1,this.alienSpeed=3,this.score=0,this.isGameStarted=!1,this.failCounter=0,this.generateAliens()}generateAliens(){this.alienCount=this.difficulty*5,this.aliens=Array.from({length:this.alienCount},(n,t)=>{let o=t%this._cols,r=Math.floor(t/this._cols);return{x:100+o*this._spacingX,y:50+r*this._spacingY,alive:!0}})}generateMod(){this.mods.push({x:Math.floor(Math.random()*500+50),y:0,alive:!0})}},s=class extends i{constructor(){super(...arguments),this.name="spaceinvaders",this.author="Jakub Skibicki",this.state=new e,this.outputSpec=`
    output:
        playerX: int, <0, 600>;
        playerSpeed: int, <1, 10>;
        laserY: int, <-1, 600>; # -1 means no laser
        laserSpeed: int, <1, 50>;
        aliens: [{x: int, <0, 600>, y: int, <0, 400>, alive: boolean}];
        difficulty: int, <1,10>;
        alienDirection: int, {-1, 1};
        alienSpeed: int, <1, 5>;
        alienCount; int, <0,50>;
        mods: [{x: int, <0, 600>, y: int, <0, 400>, alive: boolean}];
        modSpeed: int, <1, 10>;
        modChance: float, <0, 1>;
        laserAmount = int, <0, 100>;
        score: int, <0, inf>;
        isGameStarted: boolean;
        failCounter: int, <0, inf>;

        default values:
        playerX: 300;
        playerSpeed: 5;
        laserY: -1;
        laserSpeed: 30;
        difficulty: 1;
        alienDirection: 1;
        alienSpeed: 3;
        alienCount: 5;
        modSpeed: 8;
        modChance: 0.2;
        laserAmount: 0;
        score: 0;
        isGameStarted: false;
        failCounter: 0;
    `,this.players=[new a(0,!0,"Player 1",{move:0,shoot:0},{a:{variableName:"move",pressedValue:-1,releasedValue:0},d:{variableName:"move",pressedValue:1,releasedValue:0},ArrowLeft:{variableName:"move",pressedValue:-1,releasedValue:0},ArrowRight:{variableName:"move",pressedValue:1,releasedValue:0}," ":{variableName:"shoot",pressedValue:1,releasedValue:0}},"<move>: value of {-1, 0, 1}; <shoot>: value of {0, 1}, 0: not shoot, 1: shoot",{left:"[A]",right:"[D]",shoot:"[SPACE]"})]}};export{e as a,s as b};

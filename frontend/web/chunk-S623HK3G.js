import{a as o,b as s}from"./chunk-WIJH3ME2.js";var n=7,r=120,P=r*2;function c(e){if(e!==null)return{branch:null};let t=Math.random();return t<.4?{branch:"left"}:t<.8?{branch:"right"}:{branch:null}}function i(){let e=[];for(let t=0;t<n;t++){let h=t>0?e[t-1].branch:null;e.push(c(h))}return e[0].branch=null,e}var a=class{constructor(){this.positionP1="left",this.scoreP1=0,this.timeLeftP1=r,this.isGameOverP1=!1,this.isDeadP1=!1,this.visibleTreeLayoutP1=i(),this.levelP1=1,this.chopsThisLevelP1=0,this.chopsToNextLevelP1=20,this.positionP2="left",this.scoreP2=0,this.timeLeftP2=r,this.isGameOverP2=!1,this.isDeadP2=!1,this.visibleTreeLayoutP2=i(),this.levelP2=1,this.chopsThisLevelP2=0,this.chopsToNextLevelP2=20}},l=class extends o{constructor(){super(...arguments),this.name="timberman",this.author="Colin Sud\xF3\u0142",this.state=new a,this.outputSpec=`
        Both players run independent games side by side. All fields below exist for
        P1 (Player 1) and P2 (Player 2) \u2014 e.g. positionP1 / positionP2.

        input:
            chop:    0 = no action | 1 = chop left | 2 = chop right
            restart: 1 = restart this player's game (only works when isGameOver is true)

        output:
            positionP1 / positionP2: 'left' | 'right'
                Which side of the tree the player is currently standing on.

            scoreP1 / scoreP2: int >= 0
                Number of successful chops (each safe chop = +1).

            timeLeftP1 / timeLeftP2: float [0, 240]
                Remaining time. Drains every frame; each successful chop adds time back.
                Reaches 0 \u2192 game over by timeout (isDead stays false).

            isGameOverP1 / isGameOverP2: boolean
                True when the player's game has ended, either by branch hit or timeout.

            isDeadP1 / isDeadP2: boolean
                True when the player was killed by chopping into a branch.
                False when the game ended by running out of time.

            visibleTreeLayoutP1 / visibleTreeLayoutP2: { branch: 'left' | 'right' | null }[]  (length: 7)
                The visible tree segments, ordered bottom to top.
                [0] is the segment directly above the player \u2014 the one about to be chopped.
                If treeSegments[0].branch matches the player's current position \u2192 instant death.

            levelP1 / levelP2: int >= 1
                Current difficulty level. Goes up as the player accumulates enough chops.
                Higher level = smaller time bonus per chop.

            chopsThisLevelP1 / chopsThisLevelP2: int >= 0
                Chops completed so far toward the next level-up.

            chopsToNextLevelP1 / chopsToNextLevelP2: int >= 0
                Total chops needed this level to advance to the next one.

        default values (at game start):
            positionP1/P2: 'left'  |  scoreP1/P2: 0  |  timeLeftP1/P2: 120
            isGameOverP1/P2: false  |  isDeadP1/P2: false
            levelP1/P2: 1  |  chopsThisLevelP1/P2: 0  |  chopsToNextLevelP1/P2: 20
    `,this.players=[new s(0,!0,"Player 1",{chop:0,restart:0},{a:{variableName:"chop",pressedValue:1,releasedValue:0},d:{variableName:"chop",pressedValue:2,releasedValue:0}," ":{variableName:"restart",pressedValue:1,releasedValue:0}},"<chop>: {0: none, 1: chop left, 2: chop right}; <restart>: 1=restart",{chopLeft:"[A]",chopRight:"[D]",restart:"[Space]"}),new s(1,!1,"Player 2",{chop:0,restart:0},{ArrowLeft:{variableName:"chop",pressedValue:1,releasedValue:0},ArrowRight:{variableName:"chop",pressedValue:2,releasedValue:0},Enter:{variableName:"restart",pressedValue:1,releasedValue:0}},"<chop>: {0: none, 1: chop left, 2: chop right}; <restart>: 1=restart",{chopLeft:"[\u2190]",chopRight:"[\u2192]",restart:"[Enter]"})]}};export{r as a,P as b,c,i as d,a as e,l as f};
